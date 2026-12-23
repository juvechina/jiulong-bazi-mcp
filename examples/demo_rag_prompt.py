# -*- coding: utf-8 -*-
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from service.rag_engine import JiulongRAGEngine
from service.analyzer_helper import build_jiulong_prompt

def run_demo():
    print('=== 九龙八字学术派 RAG & MCP 工作原理演示 ===')
    
    # 1. 初始化 RAG 引擎（加载本地 ChromaDB 向量库与 26 篇课程教案）
    rag = JiulongRAGEngine(notes_dir='/tmp/chenguang_processed_notes', db_path='/root/jiulong-bazi-mcp/data/chroma_db')
    rag.initialize()
    
    # 2. 模拟排盘 MCP 输出的结构化八字数据
    mock_mcp_output = {
        'chart_meta': {
            'gender': '女',
            'solar_datetime': '1992-05-18 09:30',
            'day_master': '辛金'
        },
        'pillars': {
            'year': {'stem': '壬', 'branch': '申', 'ten_god': '伤官', 'nayin': '剑锋金'},
            'month': {'stem': '癸', 'branch': '丑', 'ten_god': '食神', 'nayin': '桑柘木'},
            'day': {'stem': '辛', 'branch': '巳', 'ten_god': '日主', 'nayin': '白蜡金'},
            'hour': {'stem': '甲', 'branch': '午', 'ten_god': '正财', 'nayin': '沙中金'}
        },
        'relations': {
            'clashes': ['巳申合'],
            'voids': ['申酉'],
            'storage': ['丑']
        }
    }
    
    user_question = '请帮我分析一下近年的事业走向与财富格局，并指出需要注意的命理风险。'
    print('
[用户提问]: ' + user_question)
    
    # 3. 模拟 RAG 检索九龙道长理论讲义
    print('
[RAG 知识检索]: 正在从 26 篇正统教案及表格 OCR 中匹配核心口诀...')
    snippets = rag.search('身强身弱取用神与流年断事', n_results=2)
    for idx, snip in enumerate(snippets, 1):
        score_val = round(snip.get('score', 0.0), 4)
        lesson_name = snip.get('lesson', '未知课程')
        content_preview = snip.get('content', '')[:120]
        print('  -> 命中教案 [' + str(idx) + ']《' + lesson_name + '》 (相关度分值: ' + str(score_val) + ')')
        print('     摘要: ' + content_preview + '...')
        
    # 4. 组装动态提示词 (Prompt)，准备交由大模型分析判断
    final_prompt = build_jiulong_prompt(mock_mcp_output, user_question, snippets)
    
    print('
=== [生成的大模型 Prompt 预览] ===')
    print(final_prompt[:1200] + '

... (Prompt 后续包含完整结构化八字与推演要求，可直接发送给大模型) ...')

if __name__ == '__main__':
    run_demo()
