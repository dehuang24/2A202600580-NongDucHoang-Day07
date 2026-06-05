# Báo Cáo Lab 7: Embedding & Vector Store

**Họ tên:** Nông Đức Hoàng

**Nhóm:** C3

**Ngày:** 5/6/2026

---

## 1. Warm-up (5 điểm)

### Cosine Similarity (Ex 1.1)

**High cosine similarity nghĩa là gì?**
> High cosine similarity có nghĩa là hai đoạn văn bản có chung một chủ đề hoặc mang ngữ nghĩa rất giống nhau. Trong không gian vector, thay vì đo khoảng cách vật lý, nó cho thấy hai "mũi tên" (vector) đại diện cho hai đoạn văn bản đang trỏ về gần như cùng một hướng.

**Ví dụ HIGH similarity:**
- Sentence A: "Học sinh cần nộp bài tập cuối kỳ trước thứ Sáu tuần này"
- Sentence B: "Hạn chót để sinh viên nộp tiểu luận môn học là vào ngày thứ Sáu sắp tới"
- Tại sao tương đồng: Cả hai câu đều truyền tải một thông điệp duy nhất về "deadline nộp bài vào thứ Sáu", mặc dù sử dụng từ vựng hoàn toàn khác biệt (học sinh/sinh viên, bài tập/tiểu luận, trước/hạn chót). AI dùng text embeddings sẽ nhận diện được lớp nghĩa ẩn này.

**Ví dụ LOW similarity:**
- Sentence A: "Học sinh cần nộp bài tập cuối kỳ trước thứ Sáu tuần này."
- Sentence B: "Bão số 3 đổ bộ vào đất liền gây mưa lớn diện rộng."
- Tại sao khác: Hai câu nói về hai lĩnh vực hoàn toàn không có điểm chung (giáo dục/học tập so với dự báo thời tiết). Vector của chúng sẽ trỏ về hai hướng vuông góc hoặc đối nghịch nhau trong không gian đa chiều.

**Tại sao cosine similarity được ưu tiên hơn Euclidean distance cho text embeddings?**
> Cosine similarity chỉ quan tâm đến góc (hướng ngữ nghĩa) mà bỏ qua độ lớn (độ dài văn bản). Điều này cực kỳ quan trọng vì nó cho phép một câu truy vấn rất ngắn (ví dụ: "chính sách đổi trả") có thể khớp hoàn hảo với một đoạn văn bản hướng dẫn dài 500 từ, điều mà khoảng cách Euclidean (vốn bị ảnh hưởng nặng nề bởi sự chênh lệch độ dài) sẽ đánh giá là sai lệch.

### Chunking Math (Ex 1.2)

**Document 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> *Trình bày phép tính:* $$\text{ceil}\left(\frac{\text{doc\_length} - \text{overlap}}{\text{chunk\_size} - \text{overlap}}\right)$$

Ta có: 
$$\text{ceil}\left(\frac{10000 - 50}{500 - 50}\right) = \text{ceil}\left(\frac{9950}{450}\right) = \text{ceil}(22.11) = 23$$
> *Đáp án:* Cần 23 chunks.

**Nếu overlap tăng lên 100, chunk count thay đổi thế nào? Tại sao muốn overlap nhiều hơn?**
> Nếu overlap tăng lên 100, số lượng chunk sẽ tăng lên thành 25 chunks (ceil(9900 / 400) = 24.75). Ta muốn tăng overlap để đảm bảo các câu dài hoặc các ý mạch lạc không bị đứt gãy hoàn toàn ở ranh giới cắt, giúp AI duy trì được ngữ cảnh (context) từ cuối chunk trước sang đầu chunk sau.

---

## 2. Document Selection — Nhóm (10 điểm)

### Domain & Lý Do Chọn

**Domain:** Vietnamese law (Hệ thống Pháp luật về Giao thông đường bộ Việt Nam)

**Tại sao nhóm chọn domain này?**
> *Viết 2-3 câu:* Các văn bản pháp luật về giao thông có tính ứng dụng thực tiễn rất cao đối với mọi người dân nhưng lại thường dài, sử dụng ngôn ngữ đặc thù và có nhiều quy định đan chéo nhau giữa các luật, nghị định, thông tư. Việc áp dụng Embedding & Vector Store cho domain này sẽ giúp xây dựng một hệ thống hỏi đáp (QA) pháp lý hiệu quả, cho phép trích xuất nhanh chóng, chính xác ngữ cảnh để giải đáp các thắc mắc về điều luật thay vì người dùng phải đọc thủ công hàng trăm trang tài liệu.

### Data Inventory

| # | Tên tài liệu | Nguồn | Số ký tự | Metadata đã gán |
|---|--------------|-------|----------|-----------------|
| 1 | Luật Đường bộ (Luật số 35/2024/QH15) | Quốc hội | ~ 68.000 | `type`: "Luật", `year`: 2024, `topic`: "Hạ tầng đường bộ" |
| 2 | Luật Trật tự, an toàn giao thông đường bộ (Luật số 36/2024/QH15) | Quốc hội | ~ 75.000 | `type`: "Luật", `year`: 2024, `topic`: "Quy tắc, phương tiện" |
| 3 | Luật Giao thông đường bộ (Luật số 23/2008/QH12) | Quốc hội | ~ 82.000 | `type`: "Luật", `year`: 2008, `topic`: "Luật giao thông chung" |
| 4 | Nghị định 10/2020/NĐ-CP (Quy định về kinh doanh vận tải bằng xe ô tô) | Chính phủ | ~ 45.000 | `type`: "Nghị định", `year`: 2020, `topic`: "Kinh doanh vận tải" |
| 5 | Thông tư 46/2015/TT-BGTVT (Quy định về tải trọng, khổ giới hạn đường bộ) | Bộ GTVT | ~ 38.000 | `type`: "Thông tư", `year`: 2015, `topic`: "Tải trọng, kích thước" |
### Metadata Schema

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho retrieval? |
|----------------|------|---------------|-------------------------------|
| `type` (Loại văn bản) | String | "Luật", "Nghị định", "Thông tư" | Giúp hệ thống lọc (filter) ưu tiên các văn bản có tính pháp lý cao hơn hoặc thu hẹp phạm vi tìm kiếm khi câu hỏi liên quan đến hướng dẫn chi tiết (thường nằm ở Nghị định/Thông tư). |
| `year` (Năm ban hành) | Integer | 2024, 2020, 2008 | Cực kỳ quan trọng để truy xuất văn bản mới nhất. Giúp hệ thống phân biệt và ưu tiên trả về quy định của luật hiện hành (vd: Luật 2024) thay vì luật cũ đã hết hiệu lực (Luật 2008). |
| `topic` (Chủ đề chính) | String | "Kinh doanh vận tải", "Tải trọng" | Hỗ trợ quá trình metadata filtering trước khi thực hiện vector search, giúp giới hạn không gian tìm kiếm vào đúng lĩnh vực cụ thể, làm tăng độ chính xác và giảm thiểu tỷ lệ hallucination. |

---

## 3. Chunking Strategy — Cá nhân chọn, nhóm so sánh (15 điểm)

### Baseline Analysis

Chạy `ChunkingStrategyComparator().compare()` trên 2-3 tài liệu:

| Tài liệu | Strategy | Chunk Count | Avg Length | Preserves Context? |
|---|---|---|---|---|
| Luật Đường bộ (luat1.md) | fixed_size | 353 | 498.81 | Thấp |
| | by_sentences | 310 | 508.68 | Trung bình |
| | recursive | 412 | 382.69 | Cao |
| Luật TTATGTĐB (luat2.md) | fixed_size | 398 | 498.89 | Thấp |
| | by_sentences | 353 | 503.66 | Trung bình |
| | recursive | 467 | 380.72 | Cao |

### Strategy Của Tôi

**Loại:** RecursiveChunker

**Mô tả cách hoạt động:**
> Chiến lược này sử dụng RecursiveChunker để chia nhỏ văn bản dựa trên các dấu phân cách (separators) được ưu tiên theo thứ tự từ cấp độ cấu trúc lớn đến nhỏ: \nĐiều, \nKhoản, \n\n, \n, . . Thuật toán đệ quy sẽ tìm kiếm dấu phân cách lớn nhất trước; nếu chunk thu được vẫn vượt quá chunk_size, nó sẽ tự động gọi đệ quy để cắt tại dấu phân cách nhỏ hơn tiếp theo. Cơ chế này đảm bảo rằng các đơn vị nội dung pháp lý (như một Điều luật hoặc một Khoản) được giữ trọn vẹn trong một chunk thay vì bị cắt rời một cách cơ học.

**Tại sao tôi chọn strategy này cho domain nhóm?**
> Chiến lược này sử dụng RecursiveChunker để chia nhỏ văn bản dựa trên các dấu phân cách (separators) được ưu tiên theo thứ tự từ cấp độ cấu trúc lớn đến nhỏ: \nĐiều, \nKhoản, \n\n, \n, . . Thuật toán đệ quy sẽ tìm kiếm dấu phân cách lớn nhất trước; nếu chunk thu được vẫn vượt quá chunk_size, nó sẽ tự động gọi đệ quy để cắt tại dấu phân cách nhỏ hơn tiếp theo. Cơ chế này đảm bảo rằng các đơn vị nội dung pháp lý (như một Điều luật hoặc một Khoản) được giữ trọn vẹn trong một chunk thay vì bị cắt rời một cách cơ học.

**Code snippet (nếu custom):**
```python
# Cấu hình RecursiveChunker tối ưu cho cấu trúc văn bản Luật
legal_separators = ["\nĐiều ", "\nKhoản ", "\n\n", "\n", ". ", " "]

my_chunker = RecursiveChunker(
    chunk_size=500, 
    separators=legal_separators
)
```

### So Sánh: Strategy của tôi vs Baseline

| Tài liệu | Strategy | Chunk Count | Avg Length | Retrieval Quality |
|---|---|---|---|---|
| Luật Đường bộ | best baseline (by_sentences) | 310 | 508.68 | Trung bình |
| Luật Đường bộ | của tôi (Recursive) | 412 | 382.69 | Cao |

### So Sánh Với Thành Viên Khác

| Thành viên | Strategy | Retrieval Score (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Tôi | | | | |
| [Tên] | | | | |
| [Tên] | | | | |

**Strategy nào tốt nhất cho domain này? Tại sao?**
> *Viết 2-3 câu:*

---

## 4. My Approach — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi implement các phần chính trong package `src`.

### Chunking Functions

**`SentenceChunker.chunk`** — approach:
> Dùng Regex (re.split(r'(?<=[.!?])(?:\s+|\n)', text)) để nhận diện ranh giới câu mà không làm mất dấu câu, và gom các câu lại không vượt quá max_sentences_per_chunk

**`RecursiveChunker.chunk` / `_split`** — approach:
> Đây là thuật toán đệ quy, giải thích Base case (điều kiện dừng) là khi chuỗi đã nhỏ hơn chunk_size hoặc khi hết danh sách separators, và cách thuật toán thử cắt bằng các dấu phân cách từ lớn đến nhỏ.

### EmbeddingStore

**`add_documents` + `search`** — approach:
> Tạo dict để lưu trữ in-memory và cách sử dụng hàm _dot (tích vô hướng) đã xử lý ngoại lệ chia cho 0 để xếp hạng (rank) độ tương đồng.

**`search_with_filter` + `delete_document`** — approach:
> Áp dụng vòng lặp duyệt qua in-memory list để lọc (filter) các metadata trùng khớp trước khi đưa vào hàm _search_records để đảm bảo độ chính xác.

### KnowledgeBaseAgent

**`answer`** — approach:
> Mô tả luồng xử lý RAG: Gọi hàm search lấy top_k chunks $\rightarrow$ nối chuỗi các chunks $\rightarrow$ đưa vào phần [Ngữ Cảnh] của Prompt $\rightarrow$ ép LLM chỉ trả lời dựa trên ngữ cảnh đó để chống bịa đặt (hallucination).

### Test Results

```
collected 42 items                                                                                  

tests/test_solution.py::TestProjectStructure::test_root_main_entrypoint_exists PASSED         [  2%]
tests/test_solution.py::TestProjectStructure::test_src_package_exists PASSED                  [  4%]
tests/test_solution.py::TestClassBasedInterfaces::test_chunker_classes_exist PASSED           [  7%]
tests/test_solution.py::TestClassBasedInterfaces::test_mock_embedder_exists PASSED            [  9%]
tests/test_solution.py::TestFixedSizeChunker::test_chunks_respect_size PASSED                 [ 11%]
tests/test_solution.py::TestFixedSizeChunker::test_correct_number_of_chunks_no_overlap PASSED [ 14%]
tests/test_solution.py::TestFixedSizeChunker::test_empty_text_returns_empty_list PASSED       [ 16%]
tests/test_solution.py::TestFixedSizeChunker::test_no_overlap_no_shared_content PASSED        [ 19%]
tests/test_solution.py::TestFixedSizeChunker::test_overlap_creates_shared_content PASSED      [ 21%]
tests/test_solution.py::TestFixedSizeChunker::test_returns_list PASSED                        [ 23%]
tests/test_solution.py::TestFixedSizeChunker::test_single_chunk_if_text_shorter PASSED        [ 26%]
tests/test_solution.py::TestSentenceChunker::test_chunks_are_strings PASSED                   [ 28%]
tests/test_solution.py::TestSentenceChunker::test_respects_max_sentences PASSED               [ 30%]
tests/test_solution.py::TestSentenceChunker::test_returns_list PASSED                         [ 33%]
tests/test_solution.py::TestSentenceChunker::test_single_sentence_max_gives_many_chunks PASSED [ 35%]
tests/test_solution.py::TestRecursiveChunker::test_chunks_within_size_when_possible PASSED    [ 38%]
tests/test_solution.py::TestRecursiveChunker::test_empty_separators_falls_back_gracefully PASSED [ 40%]
tests/test_solution.py::TestRecursiveChunker::test_handles_double_newline_separator PASSED    [ 42%]
tests/test_solution.py::TestRecursiveChunker::test_returns_list PASSED                        [ 45%]
tests/test_solution.py::TestEmbeddingStore::test_add_documents_increases_size PASSED          [ 47%]
tests/test_solution.py::TestEmbeddingStore::test_add_more_increases_further PASSED            [ 50%]
tests/test_solution.py::TestEmbeddingStore::test_initial_size_is_zero PASSED                  [ 52%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_content_key PASSED       [ 54%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_score_key PASSED         [ 57%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_sorted_by_score_descending PASSED [ 59%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_at_most_top_k PASSED          [ 61%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_list PASSED                   [ 64%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_non_empty PASSED                  [ 66%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_returns_string PASSED             [ 69%]
tests/test_solution.py::TestComputeSimilarity::test_identical_vectors_return_1 PASSED         [ 71%]
tests/test_solution.py::TestComputeSimilarity::test_opposite_vectors_return_minus_1 PASSED    [ 73%]
tests/test_solution.py::TestComputeSimilarity::test_orthogonal_vectors_return_0 PASSED        [ 76%]
tests/test_solution.py::TestComputeSimilarity::test_zero_vector_returns_0 PASSED              [ 78%]
tests/test_solution.py::TestCompareChunkingStrategies::test_counts_are_positive PASSED        [ 80%]
tests/test_solution.py::TestCompareChunkingStrategies::test_each_strategy_has_count_and_avg_length PASSED [ 83%]
tests/test_solution.py::TestCompareChunkingStrategies::test_returns_three_strategies PASSED   [ 85%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_filter_by_department PASSED  [ 88%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_no_filter_returns_all_candidates PASSED [ 90%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_returns_at_most_top_k PASSED [ 92%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_reduces_collection_size PASSED [ 95%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_false_for_nonexistent_doc PASSED [ 97%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_true_for_existing_doc PASSED [100%]
```

**Số tests pass:** 42 / 42

---

## 5. Similarity Predictions — Cá nhân (5 điểm)

| Pair | Sentence A | Sentence B | Dự đoán | Actual Score | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | | | high / low | | |
| 2 | | | high / low | | |
| 3 | | | high / low | | |
| 4 | | | high / low | | |
| 5 | | | high / low | | |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn nghĩa?**
> *Viết 2-3 câu:*

---

## 6. Results — Cá nhân (10 điểm)

Chạy 5 benchmark queries của nhóm trên implementation cá nhân của bạn trong package `src`. **5 queries phải trùng với các thành viên cùng nhóm.**

### Benchmark Queries & Gold Answers (nhóm thống nhất)

| # | Query | Gold Answer |
|---|-------|-------------|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |

### Kết Quả Của Tôi

| # | Query | Top-1 Retrieved Chunk (tóm tắt) | Score | Relevant? | Agent Answer (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |

**Bao nhiêu queries trả về chunk relevant trong top-3?** __ / 5

---

## 7. What I Learned (5 điểm — Demo)

**Điều hay nhất tôi học được từ thành viên khác trong nhóm:**
> *Viết 2-3 câu:*

**Điều hay nhất tôi học được từ nhóm khác (qua demo):**
> *Viết 2-3 câu:*

**Nếu làm lại, tôi sẽ thay đổi gì trong data strategy?**
> *Viết 2-3 câu:*

---

## Tự Đánh Giá

| Tiêu chí | Loại | Điểm tự đánh giá |
|----------|------|-------------------|
| Warm-up | Cá nhân | / 5 |
| Document selection | Nhóm | / 10 |
| Chunking strategy | Nhóm | / 15 |
| My approach | Cá nhân | / 10 |
| Similarity predictions | Cá nhân | / 5 |
| Results | Cá nhân | / 10 |
| Core implementation (tests) | Cá nhân | / 30 |
| Demo | Nhóm | / 5 |
| **Tổng** | | **/ 100** |
