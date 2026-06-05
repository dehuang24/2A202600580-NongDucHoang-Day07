from typing import Callable

from .store import EmbeddingStore


class KnowledgeBaseAgent:
    def __init__(self, store: EmbeddingStore, llm_fn: Callable[[str], str]) -> None:
        self.store = store
        self.llm_fn = llm_fn

    def answer(self, question: str, top_k: int = 3) -> str:
        # Bước 1: Lấy top-k tài liệu liên quan nhất
        retrieved_records = self.store.search(question, top_k=top_k)
        
        if not retrieved_records:
            return "Tôi không tìm thấy thông tin liên quan trong cơ sở dữ liệu."
            
        # Bước 2: Nối các text chunk lại với nhau làm ngữ cảnh (context)
        contexts = [record.get("content", "") for record in retrieved_records]
        context_str = "\n\n---\n\n".join(contexts)
        
        # Bước 3: Đưa context vào Prompt Template
        prompt = f"""Bạn là một trợ lý thông minh. Hãy trả lời câu hỏi của người dùng DỰA VÀO phần Ngữ Cảnh được cung cấp dưới đây. 
Nếu câu trả lời không có trong ngữ cảnh, hãy nói "Tôi không có đủ thông tin để trả lời". Không tự bịa thông tin.

[Ngữ Cảnh]:
{context_str}

[Câu Hỏi]: {question}

[Câu Trả Lời]:"""
        
        # Bước 4: Gọi LLM
        return self.llm_fn(prompt)