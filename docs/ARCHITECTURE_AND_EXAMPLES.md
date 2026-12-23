# 九龙八字 MCP 工作原理与使用示例

## 数据流转架构

```text
排盘 MCP (JSON)
       │
       ▼
提取日主 / 十神 / 刑冲合害
       │
       ▼
JiulongRAGEngine (ChromaDB + 讲义/OCR 切片)
       │
       ▼
build_jiulong_prompt() ──▶ LLM 输出（附讲义依据）
```

## 核心设计
1. **结构化输入**：接收排盘 MCP 提供的规范化四柱、十神及关系数据。
2. **RAG 向量召回**：基于 `shibing624/text2vec-base-chinese` 在本地 ChromaDB 中精准检索李九龙道长 26 篇核心课程（含表格与截图 OCR）。
3. **带溯源约束的 Prompt 拼装**：动态生成带有「理论锚点 [1] [2]」的提示词，供大模型进行有据可依的学术派推演。

## 典型用例与测试
运行以下命令可直接体验 RAG 检索与 Prompt 拼装：
```bash
python3 examples/demo_rag_prompt.py
```
