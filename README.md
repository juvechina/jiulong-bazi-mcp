# 九龙八字学术派理论 RAG & MCP 服务 (jiulong-bazi-mcp)

<div align="center">

<img src="docs/banner.svg" alt="小喵命理 · 九龙八字学术派理论 RAG" width="620"/>

# 小喵命理 · 九龙八字学术派理论 RAG & MCP 服务

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Protocol: Model Context Protocol](https://img.shields.io/badge/protocol-Model%20Context%20Protocol-green.svg)](https://modelcontextprotocol.io/)

**由 [小喵命理](https://www.zwds.org) 官方出品** · 学术派传统子平八字知识库与 RAG 校验服务

🌐 [小喵命理官网](https://www.zwds.org) &nbsp;|&nbsp; 🧭 [八字排盘在线体验](https://bz.zwds.org) &nbsp;|&nbsp; 🐾 [排盘平台](https://pp.zwds.org)

</div>

本服务专为传统子平八字**学术派**打造，融合了全真教龙门派/嵩山中岳庙传承弟子 **李九龙（九龙道长）** 的正统八字基础与进阶课程体系。

通过 **RAG（检索增强生成）** 与 **Model Context Protocol (MCP)** 架构，将 26 篇核心理论教案（含数百张表格与图解 OCR 识别结果）结构化向量化，为大模型（Claude、Cursor 等）提供正统的学术派理论检索、命理锚定与断盘规则校验能力。

## 传承背景

- **导师**：李九龙（九龙道长）
- **渊源**：河南登封嵩山中岳庙全真教弟子，精研传统子平命理、干支象法及道家易学。
- **核心理论体系**：涵盖八字排盘流程、燥湿平衡、阴阳平衡、十神吉凶比例、地支刑冲破害、墓库空亡、身强身弱取用、婚姻核心原则及流年应期断事。

---

## 核心功能 (MCP Tools)

1. **`search_jiulong_theory`**：
   - 检索九龙八字理论知识库（RAG），支持按关键词、课程主题精准查询九龙道长原版口诀与判定标准。
2. **`query_bazi_rules`**：
   - 结构化查询九龙八字核心断盘法则（如燥湿平衡、墓库刑冲、婚姻核心原则）。
3. **`validate_bazi_analysis`**：
   - 校验大模型生成的八字分析草稿是否符合九龙八字学术派正统学理，自动打上理论出处标记。

---

## 快速安装与配置

### 1. 克隆仓库
```bash
git clone https://github.com/juvechina/jiulong-bazi-mcp.git
cd jiulong-bazi-mcp
```

### 2. 安装依赖
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install mcp pillow pytesseract python-docx chromadb sentence-transformers
```

### 3. 配置 Cursor / Claude Desktop
在 `claude_desktop_config.json` 或 Cursor MCP 配置文件中添加：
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

本项目由 **小喵命理** 团队出品与维护。致力于用现代工程化方式重构传统命理体验。

- 🌐 **官方网站**：[https://www.zwds.org](https://www.zwds.org)
- 🧭 **八字排盘**：[https://bz.zwds.org](https://bz.zwds.org)
- 🐾 **排盘平台**：[https://pp.zwds.org](https://pp.zwds.org)

## 开源协议

本项目采用 [MIT License](LICENSE) 授权许可。欢迎提交 Issue 与 Pull Request 共同完善传统子平学术派命理体系！
