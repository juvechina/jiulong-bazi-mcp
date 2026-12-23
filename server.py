import argparse
import sys
import json
from mcp.server.fastmcp import FastMCP
from service.rag_engine import JiulongRAGEngine
from service.analyzer_helper import extract_search_queries, build_jiulong_annotations

# Initialize FastMCP server
mcp = FastMCP("jiulong-bazi-mcp")

# Initialize RAG engine
rag_engine = JiulongRAGEngine()

@mcp.tool()
def annotate_bazi_draft(draft_text: str, user_question: str = "", n_results: int = 4) -> str:
    """
    输入大模型第一轮生成的命理分析/要点结论以及用户问题，
    九龙 MCP 自动提取命理特征与用户关切，在全量子平教案与 OCR 表格中进行多路 RAG 检索，
    输出纯净、干货的九龙道长学术派批注。
    
    参数:
        draft_text: 大模型初版生成的命理分析段落或论断要点
        user_question: 用户的原始提问（用于指导 RAG 精准对齐业务诉求）
        n_results: 检索匹配的核心理论片段数量（默认4条）
    """
    try:
        queries = extract_search_queries(draft_text, user_question=user_question)
        all_snippets = []
        seen_keys = set()
        for q in queries:
            # 适当降低温度/控制检索粒度，多路召回
            results = rag_engine.search(q, n_results=2)
            for r in results:
                content_snippet = r.get("content", "").strip()
                key = (r.get("lesson"), content_snippet[:50])
                if key not in seen_keys and len(content_snippet) > 30:
                    seen_keys.add(key)
                    all_snippets.append(r)
            if len(all_snippets) >= n_results:
                break

        # 如果召回不足，用默认核心主题兜底
        if len(all_snippets) < 2:
            fallback_hits = rag_engine.search("身强身弱取用神与流年断事", n_results=2)
            for r in fallback_hits:
                key = (r.get("lesson"), r.get("content", "")[:50])
                if key not in seen_keys:
                    seen_keys.add(key)
                    all_snippets.append(r)

        annotation = build_jiulong_annotations(all_snippets[:n_results])
        return annotation
    except Exception as e:
        return f"【九龙学术派批注处理异常】: {str(e)}"

@mcp.tool()
def search_jiulong_theory(query: str, n_results: int = 3) -> str:
    """
    检索九龙八字学术派理论知识库（RAG），支持按关键词查询九龙道长原版课程讲义、口诀及表格OCR内容。
    """
    try:
        results = rag_engine.search(query, n_results=n_results)
        if not results:
            return json.dumps({"status": "not_found", "message": "未在九龙八字理论库中检索到相关内容。"}, ensure_ascii=False)
        return json.dumps({"status": "success", "results": results}, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

@mcp.tool()
def validate_bazi_analysis(analysis_text: str) -> str:
    """
    校验大模型生成的八字分析草稿并返回命主批注。
    """
    return annotate_bazi_draft(analysis_text)

def main():
    parser = argparse.ArgumentParser(description="九龙八字学术派理论 RAG & MCP 服务")
    parser.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], default="stdio", help="传输协议")
    parser.add_argument("--host", default="127.0.0.1", help="主机地址")
    parser.add_argument("--port", type=int, default=18106, help="端口")
    args = parser.parse_args()

    print(f"Starting Jiulong Bazi RAG MCP Server (transport={args.transport})...", file=sys.stderr)
    rag_engine.initialize()

    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    elif args.transport == "sse":
        mcp.run(transport="sse")
    else:
        mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
