# 九龙八字理论 MCP 服务 (jiulong-bazi-mcp)

基于**全真教龙门派/嵩山中岳庙传承弟子李九龙（九龙道长）**正统传统子平八字学术派理论构建的 **Model Context Protocol (MCP)** 服务。

本服务内置了完整的九龙八字基础及进阶课程知识库（含 26 篇核心理论教案、表格数据及数百张图表 OCR 识别结果），通过 RAG（检索增强生成）与规则校验机制，为 LLM（Claude、Cursor 等）提供精准、正统的八字学术派理论检索、标记与断盘校验能力。

## 传承背景

- **导师**：李九龙（九龙道长）
- **渊源**：河南登封嵩山中岳庙全真教弟子，精研传统子平命理、盲派干支象法及道家易学。
- **核心理论体系**：强调“看八字流程顺序、燥湿平衡、阴阳平衡、十神吉凶比例、地支刑冲破害、墓库空亡、身强身弱取用、婚姻核心原则及流年应期断事”。

---

## 核心功能 (MCP Tools)

1. **`search_jiulong_theory`**：
   - 检索九龙八字理论知识库（RAG），支持按关键词、课程主题（如婚姻、格局、身强身弱、十神比例）精准查询九龙道长原版口诀与判定标准。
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
      "command": "python",
      "args": ["/path/to/jiulong-bazi-mcp/src/server.py"]
    }
  }
}
```

## License
MIT
