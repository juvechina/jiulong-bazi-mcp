import re

def extract_search_queries(draft_text: str, user_question: str = "", chart_context: str = "") -> list[str]:
    """
    同时从八字命盘结构数据、用户提问和大模型初审草稿中提取核心命理关键词与典型场景短语，
    确保 RAG 检索能 100% 精准对照出九龙讲义里的典型场景与实战口诀。
    """
    queries = []
    
    # 1. 优先将用户的原始提问加入检索词
    if user_question and len(user_question.strip()) > 1:
        queries.append(user_question.strip())

    # 2. 从排盘硬数据（chart_context）中直接提取关键命理特征（如格局、刑冲合害、神煞、旺衰等）
    if chart_context and len(chart_context.strip()) > 5:
        chart_keywords = [
            "正财格", "偏财格", "正官格", "七杀格", "正印格", "偏印格", "食神格", "伤官格", 
            "子午冲", "卯酉冲", "寅申冲", "巳亥冲", "辰戌冲", "丑未冲", 
            "三合", "六合", "三刑", "华盖", "太极贵人", "天乙贵人", "空亡", "墓库", "阳刃", "劫财",
            "身强", "身弱", "从强", "从弱", "调候", "燥湿"
        ]
        for kw in chart_keywords:
            if kw in chart_context:
                queries.append(f"{kw} 判定与应用场景")
        
        # 提取排盘数据的核心干支行
        chart_lines = [l.strip() for l in chart_context.splitlines() if l.strip() and not l.startswith("【")]
        if chart_lines:
            queries.append(" ".join(chart_lines[:3])[:80])

    keywords_map = {
        "强弱": ["身强", "身弱", "日主强弱", "日元强弱", "得令", "失令", "通根"],
        "格局": ["正官格", "七杀格", "正印格", "偏印格", "枭神", "食神格", "伤官格", "正财格", "偏财格", "格局"],
        "燥湿平衡": ["燥湿", "调候", "湿土", "燥土", "寒暖", "冬生", "夏生"],
        "刑冲合害": ["三刑", "六冲", "相冲", "天克地冲", "六合", "三合", "三会", "相穿", "六害", "相破"],
        "墓库空亡": ["辰戌丑未", "墓库", "开库", "闭库", "空亡", "旬空"],
        "婚姻情感": ["婚姻", "配偶宫", "夫妻星", "二婚", "感情", "婚恋", "合婚"],
        "事业流年": ["流年", "大运", "岁运并临", "发财", "官运", "事业", "应期"]
    }

    combined_text = draft_text + " " + user_question + " " + chart_context
    found_topics = []
    for topic, kw_list in keywords_map.items():
        if any(kw in combined_text for kw in kw_list):
            found_topics.append(topic)

    clean_lines = [l.strip() for l in draft_text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if clean_lines:
        queries.append(clean_lines[0][:80])

    for topic in found_topics[:5]:
        queries.append(f"{topic} 判定规则与核心口诀")

    if not queries:
        queries.append(draft_text[:100])

    return list(dict.fromkeys(queries))


def build_jiulong_annotations(rag_snippets: list[dict]) -> str:
    """
    输出精炼的九龙道长批注，清理掉所有带“# 课程文件：”的冗余标题头，
    只保留干货理论和典型场景口诀内容。
    """
    if not rag_snippets:
        return "九龙道长批注如下：" + chr(10) + "暂无特定理论批注，严格遵循子平八字正统法则推演。"

    lines = ["九龙道长批注如下："]
    valid_idx = 1
    for item in rag_snippets:
        content = item.get("content", "").strip()
        # 过滤掉 RAG 文本块中可能包含的 # 课程文件标题行
        clean_lines = []
        for line in content.splitlines():
            line_str = line.strip()
            if line_str.startswith("#") or "课程文件：" in line_str or "--- [表格" in line_str:
                continue
            if line_str:
                clean_lines.append(line_str)
        
        final_content = " ".join(clean_lines)
        if len(final_content) > 15:
            lines.append(f"{valid_idx}、{final_content}")
            valid_idx += 1

    if valid_idx == 1:
        # 如果过滤后为空，回退保留原始内容
        for idx, item in enumerate(rag_snippets, 1):
            content = " ".join(item.get("content", "").strip().splitlines())
            lines.append(f"{idx}、{content}")

    return chr(10).join(lines)
