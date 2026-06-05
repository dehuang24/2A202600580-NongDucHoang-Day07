import os

from src.chunking import RecursiveChunker
from src.models import Document
from src.embeddings import MockEmbedder
from src.store import EmbeddingStore
from src.agent import KnowledgeBaseAgent

def mock_llm_function(prompt: str) -> str:
    return "Dựa trên luật hiện hành, hệ thống đã trích xuất thành công dữ liệu."

def main():
    data_dir = "data"
    files = ["luat1.md", "luat2.md", "luat3.md", "luat4.md", "luat5.md"]
    
    chunker = RecursiveChunker(chunk_size=500)
    embedder = MockEmbedder() 
    store = EmbeddingStore(collection_name="law_database", embedding_fn=embedder)
    
    print("Đang xử lý và lưu văn bản vào Vector Store (Xin chờ vài giây)...")
    all_documents = []
    
    # Tạo một biến đếm để làm ID cho các chunk
    chunk_counter = 0 
    
    for file in files:
        path = os.path.join(data_dir, file)
        if os.path.exists(path):
            print(f"- Đang đọc file: {file}")
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
                chunks = chunker.chunk(text)
                for chunk in chunks:
                    # SỬA LỖI Ở ĐÂY: Thêm tham số id=doc_id
                    doc_id = f"chunk_{chunk_counter}"
                    doc = Document(id=doc_id, content=chunk, metadata={"source": file})
                    all_documents.append(doc)
                    chunk_counter += 1
        else:
            print(f"Không tìm thấy {path}")

    if not all_documents:
        print("\nLỖI: Không đọc được dữ liệu. Hãy kiểm tra lại thư mục data!")
        return

    store.add_documents(all_documents)
    print(f"\nĐã lưu {len(all_documents)} chunks vào Vector Store!")

    agent = KnowledgeBaseAgent(store=store, llm_fn=mock_llm_function)

    queries = [
        "Người đủ 16 tuổi có được phép điều khiển xe gắn máy có dung tích xi-lanh dưới 50 cm3 không?",
        "Xe ô tô kinh doanh vận tải hành khách bằng taxi phải đáp ứng các yêu cầu gì về thiết bị tính tiền?",
        "Chiều cao xếp hàng hóa tối đa cho phép đối với xe tải thùng hở có khối lượng chuyên chở 5 tấn là bao nhiêu?",
        "Khi tham gia giao thông, người điều khiển xe mô tô hai bánh có được phép kéo theo xe khác hoặc vật khác không?",
        "Quỹ đất dành cho kết cấu hạ tầng giao thông đường bộ đối với đô thị loại đặc biệt được quy định tỷ lệ bao nhiêu?"
    ]

    for i, q in enumerate(queries):
        print(f"\n[Query {i+1}]: {q}")
        
        retrieved_records = store.search(q, top_k=1)
        
        if retrieved_records:
            top_record = retrieved_records[0]
            top_content = top_record.get("content", "")
            top_score = top_record.get("score", "N/A") 
            
            print(f"➜ Top-1 Chunk: {top_content[:150]}...")
            print(f"➜ Score:       {top_score}")
        else:
            print("➜ Top-1 Chunk: Không tìm thấy!")
            print("➜ Score:       N/A")

        answer = agent.answer(q, top_k=3)
        print(f"➜ Agent Answer: {answer}")

if __name__ == "__main__":
    main()