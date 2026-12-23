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
1. 用户提交八字
       │
       ▼
【第 1 步：排盘 MCP】
   - 输出四柱、藏干、十神、纳音、神煞等结构化八字排盘数据
       │
       ▼
【第 2 步：大模型初审（要点草稿）】
   - 基于排盘数据与用户问题，提炼生成初版命理断语（一段话）
       │
       ▼
【第 3 步：九龙学术派 RAG MCP (annotate_bazi_draft)】
   - 输入：大模型初审断语（一段话）
   - 检索：ChromaDB 26 篇正统课件与 OCR 表格知识库
   - 输出：命主的学术派理论批注与出处依据
       │
       ▼
【第 4 步：提示词合并与管理员模板包装】
   - 合并：排盘数据 + 命主学术批注 + 管理员后台提示词库 (prompt_templates)
       │
       ▼
【大模型终审输出】
   - 吐出逻辑严密、推演闭环、带正统九龙学术出处的最终报告
```

---

## 核心功能与 API 调用片段

### 1. 核心工具：`annotate_bazi_draft`（输入一段话，输出命主批注）

这是九龙 MCP 最核心的调用方式。上层只需传入大模型初审的一段话，九龙 MCP 自动完成语义与特征拆解、RAG 向量检索，并返回格式化的命理批注：

```python
from service.rag_engine import JiulongRAGEngine
from service.analyzer_helper import extract_search_queries, build_jiulong_annotations

# 1. 初始化 RAG 引擎
rag = JiulongRAGEngine(notes_dir="/tmp/chenguang_processed_notes", db_path="data/chroma_db")
rag.initialize()

# 2. 大模型初版断语草稿（输入一段话）
llm_draft = """
命主辛金生于丑月，局中癸水食神透干泄气，日支巳火坐配偶宫，时柱甲午财官两旺。
初断：日元偏弱，丑月天寒地冻急需巳火午火暖局调候，但原局见巳申合，恐食神生财不力，财多身弱担不起财。婚姻方面配偶宫受刑合，感情易有波折暗涌。
"""

# 3. 提取特征关键词并检索九龙道长讲义
queries = extract_search_queries(llm_draft)
snippets = []
for q in queries:
    snippets.extend(rag.search(q, n_results=2))

# 4. 生成命主的学术派批注（输出）
annotation = build_jiulong_annotations(llm_draft, snippets[:3])
print(annotation)
```

---

## MCP 实际输出效果示例 (Output Demo)

当大模型输入初版草稿调用 `annotate_bazi_draft` 工具时，九龙 MCP 返回的标准命主批注示例如下：

```markdown
【九龙道长学术派·命理批注与学术出处】
经检索河南登封中岳庙全真教李九龙（九龙道长）正统子平八字学术派课程讲义与图表，对上述分析特作如下学术批注与理论锚定：

▶ 批注依据 [1]《第二十-二十二课日元身强身弱理论》 (关联度: 94.1182)：
  一下子喜用变成了忌凶，命主将发生重大变化，喜用克泄耗的能量。财才，官杀，食伤。从弱格的八字遇到比劫运，易破财。

▶ 批注依据 [2]《第十六课地支六害六破详解(1)》 (关联度: 108.5855)：
  此命局天克地冲年柱乙丑日柱己未，天干乙木克己土，地支丑未冲。

▶ 批注依据 [3]《第三课如何看一个人何时能发财》 (关联度: 123.3103)：
  丁火日柱身弱但是他的八字有财，这叫做身弱财旺，这个财非常旺，因为酉酉自刑，大运流年遇印枭比劫就发财。

【终审推演指令要求】
1. 上述九龙道长正统讲义为终审分析的最高学术依据，若初版判断中存在与上述讲义冲突之处（如调候取用、合化条件、强弱分寸），必须以上述讲义为准进行修正；
2. 输出最终结论时，要求逻辑严谨、推演闭环，并在关键论断处明确标注理论来源出处，严禁泛泛而谈或盲目迎合。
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
