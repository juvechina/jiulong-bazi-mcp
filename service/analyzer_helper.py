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
    输入大模型初审草稿，输出精炼的九龙道长批注。
    格式纯粹直接：
    九龙道长批注如下：
    1、...
    2、...
    """
    if not rag_snippets:
        return "九龙道长批注如下：" + chr(10) + "暂无特定理论批注，严格遵循子平八字正统法则推演。"

    lines = ["九龙道长批注如下："]
    for idx, item in enumerate(rag_snippets, 1):
        content = item.get("content", "").strip()
        clean_content = " ".join(content.splitlines())
        lines.append(f"{idx}、{clean_content}")

    return chr(10).join(lines)
