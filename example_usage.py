#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF RAG 使用示例
基於 pdfplumber 的輕量級 PDF 檢索增強生成系統
"""

from pdf_rag import PDFRAG
import os

def simple_example():
    """
    簡單使用示例
    """
    print("=== PDF RAG 使用示例 ===\n")
    
    # 初始化 RAG 系統
    print("1. 初始化 RAG 系統...")
    rag = PDFRAG()
    
    # 處理 PDF 文件
    pdf_path = "sample.pdf"  # 請替換為您的 PDF 文件路徑
    
    if os.path.exists(pdf_path):
        print(f"2. 處理 PDF 文件: {pdf_path}")
        rag.process_pdf(pdf_path)
        
        # 顯示統計信息
        stats = rag.get_statistics()
        print("\n3. 文檔統計信息:")
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        # 交互式搜索
        print("\n4. 開始搜索（輸入 'quit' 退出）:")
        while True:
            query = input("\n請輸入您的問題: ").strip()
            if query.lower() == 'quit':
                break
            
            if query:
                results = rag.search(query, top_k=3)
                print(f"\n找到 {len(results)} 個相關結果:")
                
                for i, result in enumerate(results, 1):
                    print(f"\n結果 {i}:")
                    print(f"  相似度: {result['score']:.3f}")
                    print(f"  類型: {result['type']}")
                    print(f"  頁面: {result['page']}")
                    print(f"  內容: {result['content'][:300]}...")
    
    else:
        print(f"PDF 文件不存在: {pdf_path}")
        print("請將您的 PDF 文件放在當前目錄並命名為 'sample.pdf'")

def batch_process_example():
    """
    批次處理示例
    """
    print("=== 批次處理示例 ===\n")
    
    # 初始化 RAG
    rag = PDFRAG()
    
    # 處理多個 PDF 文件
    pdf_files = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]  # 請替換為您的文件列表
    
    for pdf_file in pdf_files:
        if os.path.exists(pdf_file):
            print(f"處理文件: {pdf_file}")
            rag.process_pdf(pdf_file)
            
            # 保存索引
            output_dir = f"index_{pdf_file.replace('.pdf', '')}"
            rag.save_index(output_dir)
            print(f"索引已保存到: {output_dir}\n")
        else:
            print(f"文件不存在: {pdf_file}")

def load_and_search_example():
    """
    載入已保存的索引並搜索
    """
    print("=== 載入索引示例 ===\n")
    
    # 初始化 RAG
    rag = PDFRAG()
    
    # 載入已保存的索引
    index_dir = "output_index"
    if os.path.exists(index_dir):
        print(f"載入索引: {index_dir}")
        rag.load_index(index_dir)
        
        # 測試搜索
        test_queries = [
            "文檔的主要內容",
            "表格數據",
            "重要結論"
        ]
        
        for query in test_queries:
            print(f"\n查詢: {query}")
            results = rag.search(query, top_k=2)
            
            for i, result in enumerate(results, 1):
                print(f"結果 {i}: {result['content'][:150]}...")
    else:
        print(f"索引目錄不存在: {index_dir}")

if __name__ == "__main__":
    # 運行簡單示例
    simple_example()
    
    # 取消註釋下面的行來運行其他示例
    # batch_process_example()
    # load_and_search_example()