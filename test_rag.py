#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF RAG 功能測試腳本
"""

import os
import sys
from pdf_rag import PDFRAG

def test_basic_functionality():
    """
    測試基本功能
    """
    print("=== 測試基本功能 ===")
    
    try:
        # 初始化 RAG
        rag = PDFRAG()
        print("✅ RAG 系統初始化成功")
        
        # 測試嵌入模型
        test_text = "這是一個測試文本"
        embedding = rag.embedding_model.encode([test_text])
        print(f"✅ 嵌入模型測試成功，維度: {embedding.shape[1]}")
        
        # 測試文本清理
        test_dirty_text = "  這是一個  測試文本  \n\n  包含多餘空白  "
        cleaned_text = rag.clean_text(test_dirty_text)
        print(f"✅ 文本清理測試成功: '{cleaned_text}'")
        
        # 測試文本分塊
        long_text = "第一句。第二句！第三句？第四句。第五句！第六句？第七句。第八句！第九句？第十句。"
        chunks = rag.chunk_text(long_text, 50)
        print(f"✅ 文本分塊測試成功，分為 {len(chunks)} 個塊")
        
        return True
        
    except Exception as e:
        print(f"❌ 基本功能測試失敗: {e}")
        return False

def test_table_processing():
    """
    測試表格處理功能
    """
    print("\n=== 測試表格處理功能 ===")
    
    try:
        rag = PDFRAG()
        
        # 模擬表格數據
        table_data = [
            ["姓名", "年齡", "職業"],
            ["張三", "25", "工程師"],
            ["李四", "30", "設計師"],
            ["王五", "28", "產品經理"]
        ]
        
        # 創建模擬表格對象
        class MockTable:
            def extract(self):
                return table_data
        
        mock_table = MockTable()
        table_text = rag.extract_table_text(mock_table)
        
        print("✅ 表格處理測試成功")
        print(f"表格文本: {table_text[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ 表格處理測試失敗: {e}")
        return False

def test_index_operations():
    """
    測試索引操作
    """
    print("\n=== 測試索引操作 ===")
    
    try:
        rag = PDFRAG()
        
        # 創建測試文檔
        test_documents = [
            "這是第一個測試文檔，包含一些重要信息。",
            "第二個文檔討論了機器學習的應用。",
            "第三個文檔介紹了自然語言處理技術。",
            "第四個文檔包含了數據分析的結果。"
        ]
        
        # 模擬內容列表
        content_list = [
            {'type': 'text', 'content': doc, 'page': i+1}
            for i, doc in enumerate(test_documents)
        ]
        
        # 構建索引
        rag.build_index(content_list)
        print("✅ 索引構建成功")
        
        # 測試搜索
        results = rag.search("機器學習", top_k=2)
        print(f"✅ 搜索測試成功，找到 {len(results)} 個結果")
        
        # 測試統計信息
        stats = rag.get_statistics()
        print(f"✅ 統計信息測試成功: {stats}")
        
        return True
        
    except Exception as e:
        print(f"❌ 索引操作測試失敗: {e}")
        return False

def test_save_load():
    """
    測試保存和載入功能
    """
    print("\n=== 測試保存和載入功能 ===")
    
    try:
        rag = PDFRAG()
        
        # 創建測試數據
        test_documents = [
            "保存和載入測試文檔一。",
            "保存和載入測試文檔二。"
        ]
        
        content_list = [
            {'type': 'text', 'content': doc, 'page': i+1}
            for i, doc in enumerate(test_documents)
        ]
        
        # 構建索引
        rag.build_index(content_list)
        
        # 保存索引
        test_output_dir = "test_output"
        rag.save_index(test_output_dir)
        print("✅ 索引保存成功")
        
        # 創建新的 RAG 實例並載入索引
        new_rag = PDFRAG()
        new_rag.load_index(test_output_dir)
        print("✅ 索引載入成功")
        
        # 測試載入後的搜索
        results = new_rag.search("測試", top_k=1)
        print(f"✅ 載入後搜索測試成功: {len(results)} 個結果")
        
        # 清理測試文件
        import shutil
        if os.path.exists(test_output_dir):
            shutil.rmtree(test_output_dir)
        print("✅ 測試文件清理完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 保存載入測試失敗: {e}")
        return False

def main():
    """
    主測試函數
    """
    print("開始 PDF RAG 功能測試...\n")
    
    tests = [
        test_basic_functionality,
        test_table_processing,
        test_index_operations,
        test_save_load
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                print(f"❌ 測試失敗: {test.__name__}")
        except Exception as e:
            print(f"❌ 測試異常: {test.__name__} - {e}")
    
    print(f"\n=== 測試結果 ===")
    print(f"通過: {passed}/{total}")
    print(f"成功率: {passed/total*100:.1f}%")
    
    if passed == total:
        print("🎉 所有測試通過！PDF RAG 系統運行正常。")
        return True
    else:
        print("⚠️  部分測試失敗，請檢查相關功能。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)