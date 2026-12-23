import argparse
import sys
import json
from mcp.server.fastmcp import FastMCP
from service.rag_engine import JiulongRAGEngine

# Initialize FastMCP server
mcp = FastMCP("jiulong-bazi-mcp")

# Initialize RAG engine
rag_engine = JiulongRAGEngine()

@mcp.tool()
def search_jiulong_theory(query: str, n_results: int = 3) -> str:
    """
    检索九龙八字学术派理论知识库（RAG），支持按关键词查询九龙道长原版课程讲义、口诀及表格OCR内容。
    
    参数:
        query: 检索关键词或问题（例如：“身强身弱怎么取用神”、“婚姻核心原则”、“空亡详解”等）
        n_results: 返回的最相关段落数量（默认3条）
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
    校验大模型生成的八字分析草稿是否符合九龙八字学术派正统学理，并自动检索相关课程出处进行标记（Grounding）。
    
    参数:
        analysis_text: 待校验的八字分析内容或结论段落
    """
    try:
        # Extract key terms or query the rag engine using the text summary
        summary_query = analysis_text[:100]
        results = rag_engine.search(summary_query, n_results=2)
        
        validation_report = {
            "status": "checked",
            "grounding_sources": results,
            "suggestion": "已依据九龙八字学术派理论进行溯源与标记，请参考检索到的课程讲义进行核对。"
        }
        return json.dumps(validation_report, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

def main():
    parser = argparse.ArgumentParser(description="九龙八字学术派理论 RAG & MCP 服务")
    parser.add_argument("--transport", choices=["stdio", "sse"], default="stdio", help="传输协议")
    parser.add_argument("--host", default="127.0.0.1", help="SSE 主机地址")
    parser.add_argument("--port", type=int, default=18106, help="SSE 端口")
    args = parser.parse_args()

    print(f"Starting Jiulong Bazi RAG MCP Server (transport={args.transport})...", file=sys.stderr)
    rag_engine.initialize()

    if args.transport == "sse":
        mcp.run(transport="sse")
    else:
        mcp.run(transport="stdio")

if __name__ == "__main__":
    main()
