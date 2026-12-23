import json

def build_jiulong_prompt(bazi_chart_data: dict, user_question: str, rag_snippets: list[dict]) -> str:
    """
    将排盘 MCP 输出的结构化八字数据、用户问题与 RAG 检索出来的九龙道长理论片段，
    组合成高质量提示词，交由大模型进行分析判断。
    """
    lines = ["【九龙八字学术派理论参考（来自李九龙道长正统课程讲义）】"]
    if rag_snippets:
        for idx, item in enumerate(rag_snippets, 1):
            lesson = item.get("lesson", "未知课程")
            content = item.get("content", "")
            snippet = "参考依据 " + str(idx) + "（来源：《" + lesson + "》）：
" + content + "
"
            lines.append(snippet)
    else:
        lines.append("暂无匹配的特定教案片段，请严格遵循传统子平八字正统逻辑推演。
")

    theory_context = "
".join(lines)
    chart_str = json.dumps(bazi_chart_data, ensure_ascii=False, indent=2)

    prompt = (
        "你是正统传统子平八字学术派的高级命理分析师，师承中岳庙全真教九龙道长（李九龙）。
"
        "请严格依据以下提供的【排盘 MCP 结构化八字数据】、用户问题，并结合【九龙八字学术派理论参考】中的核心口诀与判定标准进行深度分析判断。

"
        "严禁出现非八字体系的其他术数门派术语。分析必须有理有据，明确指出命理依据出自哪条理论原则。

"
        + theory_context + "

"
        "【排盘 MCP 结构化八字数据】
" + chart_str + "

"
        "【用户问题】
" + user_question + "

"
        "【推演与判断要求】
"
        "1. 先排盘过三关，分清日元强弱，取喜用与忌凶之神；
"
        "2. 结合九龙学术派的燥湿平衡、阴阳平衡与十神比例进行层次判断；
"
        "3. 紧扣用户问题，给出严谨、务实、有据可依的专业解答。"
    )
    return prompt
