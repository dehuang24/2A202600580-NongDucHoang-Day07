import os
from src.chunking import ChunkingStrategyComparator

def get_law_files_data():
    data_dir = "data"
    files = ["luat1.md", "luat2.md"]
    # Trả về một danh sách các cặp (tên file, nội dung)
    file_data = []
    for file in files:
        file_path = os.path.join(data_dir, file)
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                file_data.append((file, f.read()))
    return file_data

# 1. Lấy dữ liệu từng file
list_of_files = get_law_files_data()

# 2. Khởi tạo Comparator
comparator = ChunkingStrategyComparator()

# 3. Chạy vòng lặp cho từng tài liệu
for file_name, text_content in list_of_files:
    print(f"\n{'='*10} KẾT QUẢ CHO TÀI LIỆU: {file_name} {'='*10}")
    
    # Chạy so sánh trên nội dung của từng file
    results = comparator.compare(text_content, chunk_size=500)
    
    # In kết quả
    for strategy, stats in results.items():
        print(f"--- Strategy: {strategy} ---")
        print(f"Số lượng chunk: {stats['count']}")
        print(f"Độ dài trung bình: {stats['avg_length']}")
        print("-" * 30)