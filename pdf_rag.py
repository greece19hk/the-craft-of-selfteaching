import pdfplumber
import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple, Optional
import re
import json
from datetime import datetime
import os

class PDFRAG:
    """
    基於pdfplumber的PDF RAG系統
    專門優化表格處理和文本提取
    """
    
    def __init__(self, embedding_model_name: str = 'all-MiniLM-L6-v2'):
        """
        初始化PDF RAG系統
        
        Args:
            embedding_model_name: 嵌入模型名稱
        """
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.documents = []
        self.index = None
        self.document_metadata = []
        
    def extract_text_and_tables(self, pdf_path: str) -> List[Dict]:
        """
        使用pdfplumber提取文本和表格
        
        Args:
            pdf_path: PDF文件路徑
            
        Returns:
            包含文本和表格的列表
        """
        extracted_content = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                print(f"開始處理PDF: {pdf_path}")
                print(f"總頁數: {len(pdf.pages)}")
                
                for page_num, page in enumerate(pdf.pages):
                    print(f"處理第 {page_num + 1} 頁...")
                    
                    # 提取文本
                    text = page.extract_text()
                    if text and text.strip():
                        # 清理文本
                        cleaned_text = self.clean_text(text)
                        if cleaned_text:
                            extracted_content.append({
                                'type': 'text',
                                'content': cleaned_text,
                                'page': page_num + 1,
                                'bbox': page.bbox
                            })
                    
                    # 提取表格
                    tables = page.find_tables()
                    if tables:
                        print(f"  發現 {len(tables)} 個表格")
                        for table_num, table in enumerate(tables):
                            table_text = self.extract_table_text(table)
                            if table_text:
                                extracted_content.append({
                                    'type': 'table',
                                    'content': table_text,
                                    'page': page_num + 1,
                                    'table_id': table_num + 1,
                                    'bbox': table.bbox
                                })
                    
                    # 提取圖片（如果有）
                    images = page.images
                    if images:
                        print(f"  發現 {len(images)} 個圖片")
                        for img_num, img in enumerate(images):
                            extracted_content.append({
                                'type': 'image',
                                'content': f"圖片位於第{page_num + 1}頁",
                                'page': page_num + 1,
                                'image_id': img_num + 1,
                                'bbox': img['bbox']
                            })
        
        except Exception as e:
            print(f"PDF處理錯誤: {e}")
            return []
        
        return extracted_content
    
    def extract_table_text(self, table) -> str:
        """
        將表格轉換為結構化文本
        
        Args:
            table: pdfplumber的表格對象
            
        Returns:
            表格的文本表示
        """
        try:
            # 獲取表格數據
            table_data = table.extract()
            
            if not table_data:
                return ""
            
            # 將表格轉換為DataFrame
            df = pd.DataFrame(table_data[1:], columns=table_data[0] if table_data[0] else [f'Col{i}' for i in range(len(table_data[1]))])
            
            # 轉換為文本格式
            table_text = "表格內容:\n"
            table_text += f"列名: {' | '.join(str(col) for col in df.columns)}\n"
            
            for idx, row in df.iterrows():
                row_text = " | ".join(str(cell) for cell in row.values if pd.notna(cell))
                table_text += f"行{idx+1}: {row_text}\n"
            
            return table_text.strip()
            
        except Exception as e:
            print(f"表格處理錯誤: {e}")
            return ""
    
    def clean_text(self, text: str) -> str:
        """
        清理文本
        
        Args:
            text: 原始文本
            
        Returns:
            清理後的文本
        """
        if not text:
            return ""
        
        # 移除多餘的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符但保留中文、英文、數字和基本標點
        text = re.sub(r'[^\w\s\u4e00-\u9fff。，！？、：；""''（）【】\-\.]', '', text, flags=re.UNICODE)
        
        # 移除頁碼等不需要的內容
        text = re.sub(r'^\d+$', '', text)
        
        return text.strip()
    
    def chunk_content(self, content_list: List[Dict], chunk_size: int = 400) -> List[Dict]:
        """
        智能分塊內容
        
        Args:
            content_list: 內容列表
            chunk_size: 分塊大小
            
        Returns:
            分塊後的內容
        """
        chunks = []
        
        for item in content_list:
            content = item['content']
            
            if item['type'] == 'table':
                # 表格保持完整，不分塊
                chunks.append({
                    'text': content,
                    'type': 'table',
                    'page': item['page'],
                    'table_id': item.get('table_id'),
                    'bbox': item.get('bbox')
                })
            
            elif item['type'] == 'text':
                # 文本分塊
                text_chunks = self.chunk_text(content, chunk_size)
                for i, chunk in enumerate(text_chunks):
                    chunks.append({
                        'text': chunk,
                        'type': 'text',
                        'page': item['page'],
                        'chunk_id': i + 1,
                        'bbox': item.get('bbox')
                    })
            
            elif item['type'] == 'image':
                # 圖片描述保持完整
                chunks.append({
                    'text': content,
                    'type': 'image',
                    'page': item['page'],
                    'image_id': item.get('image_id'),
                    'bbox': item.get('bbox')
                })
        
        return chunks
    
    def chunk_text(self, text: str, chunk_size: int) -> List[str]:
        """
        文本分塊
        
        Args:
            text: 文本內容
            chunk_size: 分塊大小
            
        Returns:
            分塊後的文本列表
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        current_chunk = ""
        
        # 按句子分割
        sentences = re.split(r'([。！？])', text)
        
        for i in range(0, len(sentences), 2):
            sentence = sentences[i]
            if i + 1 < len(sentences):
                sentence += sentences[i + 1]
            
            if len(current_chunk) + len(sentence) <= chunk_size:
                current_chunk += sentence
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def build_index(self, content_list: List[Dict]):
        """
        構建向量索引
        
        Args:
            content_list: 內容列表
        """
        print("開始構建向量索引...")
        
        # 分塊
        chunks = self.chunk_content(content_list)
        self.documents = chunks
        
        print(f"總共生成 {len(chunks)} 個chunks")
        
        # 計算嵌入
        texts = [chunk['text'] for chunk in chunks]
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        
        # 創建Faiss索引
        dimension = self.embedding_model.get_sentence_embedding_dimension()
        self.index = faiss.IndexHNSWFlat(dimension, 16)  # 使用較小的M值以節省記憶體
        self.index.add(embeddings.astype('float32'))
        
        # 保存元數據
        self.document_metadata = [
            {
                'chunk_id': i,
                'type': chunk['type'],
                'page': chunk['page'],
                'text_preview': chunk['text'][:100] + '...' if len(chunk['text']) > 100 else chunk['text']
            }
            for i, chunk in enumerate(chunks)
        ]
        
        print("索引構建完成！")
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        搜索文檔
        
        Args:
            query: 查詢文本
            top_k: 返回結果數量
            
        Returns:
            搜索結果列表
        """
        if not self.index:
            print("請先構建索引！")
            return []
        
        # 計算查詢嵌入
        query_vector = self.embedding_model.encode([query])
        
        # 搜索
        scores, indices = self.index.search(
            query_vector.astype('float32'), top_k
        )
        
        results = []
        for idx, score in zip(indices[0], scores[0]):
            if idx != -1:
                chunk = self.documents[idx]
                results.append({
                    'content': chunk['text'],
                    'score': float(score),
                    'type': chunk['type'],
                    'page': chunk['page'],
                    'chunk_id': idx,
                    'metadata': self.document_metadata[idx]
                })
        
        return results
    
    def process_pdf(self, pdf_path: str):
        """
        完整處理PDF文件
        
        Args:
            pdf_path: PDF文件路徑
        """
        # 提取內容
        content_list = self.extract_text_and_tables(pdf_path)
        
        if not content_list:
            print("未提取到任何內容！")
            return
        
        # 構建索引
        self.build_index(content_list)
    
    def save_index(self, output_dir: str):
        """
        保存索引和元數據
        
        Args:
            output_dir: 輸出目錄
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 保存索引
        faiss.write_index(self.index, os.path.join(output_dir, 'faiss_index.bin'))
        
        # 保存元數據
        with open(os.path.join(output_dir, 'metadata.json'), 'w', encoding='utf-8') as f:
            json.dump(self.document_metadata, f, ensure_ascii=False, indent=2)
        
        # 保存文檔
        with open(os.path.join(output_dir, 'documents.json'), 'w', encoding='utf-8') as f:
            json.dump(self.documents, f, ensure_ascii=False, indent=2)
        
        print(f"索引已保存到: {output_dir}")
    
    def load_index(self, input_dir: str):
        """
        載入索引和元數據
        
        Args:
            input_dir: 輸入目錄
        """
        # 載入索引
        self.index = faiss.read_index(os.path.join(input_dir, 'faiss_index.bin'))
        
        # 載入元數據
        with open(os.path.join(input_dir, 'metadata.json'), 'r', encoding='utf-8') as f:
            self.document_metadata = json.load(f)
        
        # 載入文檔
        with open(os.path.join(input_dir, 'documents.json'), 'r', encoding='utf-8') as f:
            self.documents = json.load(f)
        
        print(f"索引已從 {input_dir} 載入")
    
    def get_statistics(self) -> Dict:
        """
        獲取文檔統計信息
        
        Returns:
            統計信息字典
        """
        if not self.documents:
            return {}
        
        stats = {
            'total_chunks': len(self.documents),
            'text_chunks': len([d for d in self.documents if d['type'] == 'text']),
            'table_chunks': len([d for d in self.documents if d['type'] == 'table']),
            'image_chunks': len([d for d in self.documents if d['type'] == 'image']),
            'total_pages': len(set(d['page'] for d in self.documents)),
            'average_chunk_length': np.mean([len(d['text']) for d in self.documents])
        }
        
        return stats

def main():
    """
    主函數 - 使用示例
    """
    # 初始化PDF RAG
    rag = PDFRAG()
    
    # 處理PDF（請替換為您的PDF文件路徑）
    pdf_path = "your_document.pdf"
    
    if os.path.exists(pdf_path):
        # 處理PDF
        rag.process_pdf(pdf_path)
        
        # 顯示統計信息
        stats = rag.get_statistics()
        print("\n文檔統計信息:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        # 測試搜索
        test_queries = [
            "文檔的主要內容是什麼？",
            "有什麼重要的數據或表格？",
            "結論部分說了什麼？"
        ]
        
        for query in test_queries:
            print(f"\n查詢: {query}")
            results = rag.search(query, top_k=3)
            
            for i, result in enumerate(results, 1):
                print(f"結果 {i} (相似度: {result['score']:.3f}, 類型: {result['type']}, 頁面: {result['page']}):")
                print(f"內容: {result['content'][:200]}...")
        
        # 保存索引
        rag.save_index("output_index")
        
    else:
        print(f"PDF文件不存在: {pdf_path}")

if __name__ == "__main__":
    main()