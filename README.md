# 九龙道长八字学术派理论 RAG & MCP 服务 (jiulong-bazi-mcp)

<div align="center">

<img src="docs/banner.svg" alt="小喵命理 · 九龙八字学术派理论 RAG" width="620"/>

# 小喵命理 · 九龙道长八字学术派理论 RAG & MCP 服务

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Protocol: Model Context Protocol](https://img.shields.io/badge/protocol-Model%20Context%20Protocol-green.svg)](https://modelcontextprotocol.io/)

**由 [小喵命理](https://www.zwds.org) 官方出品** · 九龙道长八字知识库与 RAG 校验服务

🌐 [小喵命理官网](https://www.zwds.org) &nbsp;|&nbsp; 🧭 [八字排盘平台](https://bz.zwds.org) &nbsp;|&nbsp; 🐾 [紫微斗数排盘平台](https://pp.zwds.org)

</div>

本服务专为传统子平八字**学术派**打造，融合了全真教龙门派/嵩山中岳庙传承弟子 **李九龙（九龙道长）** 的正统八字基础与进阶课程体系。

通过 **RAG（检索增强生成）** 与 **Model Context Protocol (MCP)** 架构，将 26 篇核心理论教案（含数百张表格与图解 OCR 识别结果）结构化向量化，为大模型（Claude、Cursor 等）提供正统的学术派理论检索、命理锚定与断盘规则校验能力。

---

## 目录

- [传承背景](#传承背景)
- [工作原理与核心架构](#工作原理与核心架构)
- [核心功能与 API 调用片段](#核心功能与-api-调用片段)
- [MCP 输出结果示例 (Output Demo)](#mcp-输出结果示例-output-demo)
- [快速开始与客户端配置](#快速开始与客户端配置)
- [开源协议与关于](#开源协议与关于)

---

## 传承背景

- **导师**：李九龙（九龙道长）
- **渊源**：河南登封嵩山中岳庙全真教弟子，精研传统子平命理、干支象法及道家易学。
- **核心理论体系**：涵盖八字排盘流程、燥湿平衡、阴阳平衡、十神吉凶比例、地支刑冲破害、墓库空亡、身强身弱取用、婚姻核心原则及流年应期断事。

---

## 工作原理与核心架构

```text
排盘 MCP (JSON 结构化八字数据)
       │
       ▼
提取特征标签 (日主、月令、刑冲合害)
       │
       ▼
JiulongRAGEngine (ChromaDB + 26 篇讲义/OCR 向量检索)
       │
       ▼
build_jiulong_prompt() ──▶ 动态生成带溯源约束的 Prompt ──▶ 大模型 (LLM) 分析判断
```

---

## 核心功能与 API 调用片段

### 1. RAG 知识检索与 Prompt 拼装 (`analyzer_helper.py`)

使用者可以将排盘 MCP 输出的结构化八字 JSON 作为输入，通过 RAG 检索九龙道长原版课程讲义，一键生成带有理论锚点溯源的 Prompt：

```python
from service.rag_engine import JiulongRAGEngine
from service.analyzer_helper import build_jiulong_prompt

# 初始化 RAG 引擎
rag = JiulongRAGEngine(notes_dir="/tmp/chenguang_processed_notes", db_path="data/chroma_db")
rag.initialize()

# 模拟排盘 MCP 输出的结构化八字数据
mock_mcp_output = {
    "chart_meta": {"gender": "女", "solar_datetime": "1992-05-18 09:30", "day_master": "辛金"},
    "pillars": {
        "year": {"stem": "壬", "branch": "申", "ten_god": "伤官"},
        "month": {"stem": "癸", "branch": "丑", "ten_god": "食神"},
        "day": {"stem": "辛", "branch": "巳", "ten_god": "日主"},
        "hour": {"stem": "甲", "branch": "午", "ten_god": "正财"}
    },
    "relations": {"clashes": ["巳申合"], "voids": ["申酉"], "storage": ["丑"]}
}

user_question = "请帮我分析一下近年的事业走向与财富格局，并指出需要注意的命理风险。"

# 检索相关教案并拼装提示词
snippets = rag.search("身强身弱取用神与流年断事", n_results=2)
final_prompt = build_jiulong_prompt(mock_mcp_output, user_question, snippets)

print(final_prompt)
```

---

## MCP 输出结果示例 (Output Demo)

当你运行 `python3 examples/demo_rag_prompt.py` 或通过 MCP 客户端调用 `build_analysis_prompt` 时，输出的完整 Prompt 结构如下：

```markdown
你是正统传统子平八字学术派的高级命理分析师，师承中岳庙全真教九龙道长（李九龙）。
请严格依据以下提供的【排盘 MCP 结构化八字数据】、用户问题，并结合【九龙八字学术派理论参考】中的核心口诀与判定标准进行深度分析判断。

严禁出现非八字体系的其他术数门派术语。分析必须有理有据，明确指出命理依据出自哪条理论原则。

【九龙八字学术派理论参考（来自李九龙道长正统课程讲义）】
参考依据 1（来源：《第二十-二十二课日元身强身弱理论》）:
身强身弱判定标准：月令当权，日主得生...（此处略去详细讲义与表格 OCR 识别原文）

参考依据 2（来源：《第三十九课流年断事》）:
流年断事核心原则：岁运并临与刑冲合害之应期...（此处略去详细口诀原文）

【排盘 MCP 结构化八字数据】
{
  "chart_meta": {
    "gender": "女",
    "solar_datetime": "1992-05-18 09:30",
    "day_master": "辛金"
  },
  "pillars": {
    "year": {
      "stem": "壬",
      "branch": "申",
      "ten_god": "伤官",
      "nayin": "剑锋金"
    },
    "month": {
      "stem": "癸",
      "branch": "丑",
      "ten_god": "食神",
      "nayin": "桑柘木"
    },
    "day": {
      "stem": "辛",
      "branch": "巳",
      "ten_god": "日主",
      "nayin": "白蜡金"
    },
    "hour": {
      "stem": "甲",
      "branch": "午",
      "ten_god": "正财",
      "nayin": "沙中金"
    }
  },
  "relations": {
    "clashes": [
      "巳申合"
    ],
    "voids": [
      "申酉"
    ],
    "storage": [
      "丑"
    ]
  }
}

【用户问题】
请帮我分析一下近年的事业走向与财富格局，并指出需要注意的命理风险。

【推演与判断要求】
1. 先排盘过三关，分清日元强弱，取喜用与忌凶之神；
2. 结合九龙学术派的燥湿平衡、阴阳平衡与十神比例进行层次判断；
3. 紧扣用户问题，给出严谨、务实、有据可依的专业解答。
```

---

## 快速开始与客户端配置

### 1. 克隆与安装
```bash
git clone https://github.com/juvechina/jiulong-bazi-mcp.git
cd jiulong-bazi-mcp

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 运行演示用例
```bash
python3 examples/demo_rag_prompt.py
```

### 3. 配置 Cursor / Claude Desktop (MCP 客户端)
在配置文件中添加：
```json
{
  "mcpServers": {
    "jiulong-bazi-mcp": {
      "command": "/绝对路径/jiulong-bazi-mcp/.venv/bin/python",
      "args": ["/绝对路径/jiulong-bazi-mcp/server.py", "--transport", "stdio"]
    }
  }
}
```

---

## 关于 · 小喵命理 🐾

<div align="center">

<img src="docs/logo-cat.svg" alt="小喵命理 水晶猫 LOGO" width="96"/>

**小喵命理 Xiaomiao Mingli**

</div>

本项目由 **小喵命理** 团队出品与维护。
- 🌐 **官方网站**：[https://www.zwds.org](https://www.zwds.org)
- 🧭 **八字排盘**：[https://bz.zwds.org](https://bz.zwds.org)
- 🐾 **排盘平台**：[https://pp.zwds.org](https://pp.zwds.org)

## 开源协议
本项目采用 [MIT License](LICENSE) 授权许可。
