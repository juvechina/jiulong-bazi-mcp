# -*- coding: utf-8 -*-
import sys
import os

# 将项目根目录加入 sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from service.rag_engine import JiulongRAGEngine
from service.analyzer_helper import extract_search_queries, build_jiulong_annotations

def run_demo():
    print("=== 九龙八字学术派 MCP：输入初版论断，输出命主批注演示 ===")

    # 1. 初始化 RAG 引擎
    rag = JiulongRAGEngine(
        notes_dir="/tmp/chenguang_processed_notes",
        db_path=os.path.join(BASE_DIR, "data", "chroma_db")
    )
    rag.initialize()

    # 2. 模拟大模型根据排盘数据生成的第一轮初版论断（一段话）
    llm_draft = """
命主辛金生于丑月，局中癸水食神透干泄气，日支巳火坐配偶宫，时柱甲午财官两旺。
初断：日元偏弱，丑月天寒地冻急需巳火午火暖局调候，但原局见巳申合，恐食神生财不力，财多身弱担不起财。婚姻方面配偶宫受刑合，感情易有波折暗涌。
"""
    print(chr(10) + "【大模型第 1 轮初审草稿（输入一段话）】:")
    print(llm_draft.strip())

    # 3. 提取特征关键词并检索九龙道长讲义
    queries = extract_search_queries(llm_draft)
    print(chr(10) + "【自动提取的学术核验维度】:", queries)

    all_snippets = []
    seen = set()
    for q in queries:
        hits = rag.search(q, n_results=2)
        for h in hits:
            key = (h.get("lesson"), h.get("content", "")[:50])
            if key not in seen:
                seen.add(key)
                all_snippets.append(h)
        if len(all_snippets) >= 3:
            break

    # 4. 生成输出：命主的学术派批注
    annotation = build_jiulong_annotations(llm_draft, all_snippets[:3])

    print(chr(10) + "【九龙 MCP 生成的命主批注（输出）】:")
    print(annotation)

if __name__ == "__main__":
    run_demo()
