import re

def extract_search_queries(draft_text: str) -> list[str]:
    """
    从大模型第一轮输出的文本中提取核心命理关键词与待核验短语，
    以便多角度检索九龙道长正统讲义与图表。
    """
    queries = []
    keywords_map = {
        "强弱": ["身强", "身弱", "日主强弱", "日元强弱", "得令", "失令", "通根"],
        "格局": ["正官格", "七杀格", "正印格", "偏印格", "枭神", "食神格", "伤官格", "正财格", "偏财格", "格局"],
        "燥湿平衡": ["燥湿", "调候", "湿土", "燥土", "寒暖", "冬生", "夏生"],
        "刑冲合害": ["三刑", "六冲", "相冲", "天克地冲", "六合", "三合", "三会", "相穿", "六害", "相破"],
        "墓库空亡": ["辰戌丑未", "墓库", "开库", "闭库", "空亡", "旬空"],
        "婚姻情感": ["婚姻", "配偶宫", "夫妻星", "二婚", "感情", "婚恋", "合婚"],
        "事业流年": ["流年", "大运", "岁运并临", "发财", "官运", "事业", "应期"]
    }

    found_topics = []
    for topic, kw_list in keywords_map.items():
        if any(kw in draft_text for kw in kw_list):
            found_topics.append(topic)

    clean_lines = [l.strip() for l in draft_text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if clean_lines:
        queries.append(clean_lines[0][:80])
        if len(clean_lines) > 1 and len(clean_lines[1]) > 5:
            queries.append(clean_lines[1][:80])

    for topic in found_topics[:3]:
        queries.append(f"{topic} 判定规则与核心口诀")

    if not queries:
        queries.append(draft_text[:100])

    return list(dict.fromkeys(queries))


def build_jiulong_annotations(draft_text: str, rag_snippets: list[dict]) -> str:
    """
    输入大模型初审草稿，输出九龙学术派的专业命主批注。
    此批注可直接作为独立片段插入后续大模型提示词，实现精准校正与理论溯源。
    """
    lines = [
        "【九龙道长学术派·命理批注与学术出处】",
        "经检索河南登封中岳庙全真教李九龙（九龙道长）正统子平八字学术派课程讲义与图表，对上述分析特作如下学术批注与理论锚定："
    ]

    if rag_snippets:
        for idx, item in enumerate(rag_snippets, 1):
            lesson = item.get("lesson", "九龙八字核心课程")
            content = item.get("content", "").strip()
            score = item.get("score")
            score_desc = f" (关联度: {round(score, 4)})" if score is not None else ""
            lines.append("")
            lines.append(f"▶ 批注依据 [{idx}]《{lesson}》{score_desc}：")
            lines.append(f"  {content}")
    else:
        lines.append("")
        lines.append("▶ 批注依据：未命中特定章节专属条目，请严格遵循九龙八字学术派之【过三关、阴阳燥湿平衡、身强身弱取用】正统法则。")

    lines.append("")
    lines.append("【终审推演指令要求】")
    lines.append("1. 上述九龙道长正统讲义为终审分析的最高学术依据，若初版判断中存在与上述讲义冲突之处（如调候取用、合化条件、强弱分寸），必须以上述讲义为准进行修正；")
    lines.append("2. 输出最终结论时，要求逻辑严谨、推演闭环，并在关键论断处明确标注理论来源出处，严禁泛泛而谈或盲目迎合。")

    return chr(10).join(lines)
