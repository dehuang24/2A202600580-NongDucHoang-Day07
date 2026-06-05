from __future__ import annotations

import math
import re

class FixedSizeChunker:
    """
    Split text into fixed-size chunks with optional overlap.
    """
    def __init__(self, chunk_size: int = 500, overlap: int = 50) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []
        if len(text) <= self.chunk_size:
            return [text]

        step = self.chunk_size - self.overlap
        chunks: list[str] = []
        for start in range(0, len(text), step):
            chunk = text[start : start + self.chunk_size]
            chunks.append(chunk)
            if start + self.chunk_size >= len(text):
                break
        return chunks


class SentenceChunker:
    """
    Split text into chunks of at most max_sentences_per_chunk sentences.
    """
    def __init__(self, max_sentences_per_chunk: int = 3) -> None:
        self.max_sentences_per_chunk = max(1, max_sentences_per_chunk)

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []
        
        # Regex bắt dấu kết thúc câu (. ! ?) theo sau là khoảng trắng hoặc xuống dòng
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])(?:\s+|\n)', text) if s.strip()]
        
        if not sentences:
            return [text]

        chunks = []
        for i in range(0, len(sentences), self.max_sentences_per_chunk):
            chunk_str = " ".join(sentences[i : i + self.max_sentences_per_chunk])
            chunks.append(chunk_str)
            
        return chunks


class RecursiveChunker:
    """
    Recursively split text using separators in priority order.
    """
    DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]

    def __init__(self, separators: list[str] | None = None, chunk_size: int = 500) -> None:
        self.separators = self.DEFAULT_SEPARATORS if separators is None else list(separators)
        self.chunk_size = chunk_size

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []
        return self._split(text, self.separators)

    def _split(self, current_text: str, remaining_separators: list[str]) -> list[str]:
        # Base case 1: Chuỗi đủ nhỏ
        if len(current_text) <= self.chunk_size:
            return [current_text]
        
        # Base case 2: Hết separator để thử -> Cắt cứng bằng FixedSizeChunker
        if not remaining_separators:
            return FixedSizeChunker(chunk_size=self.chunk_size, overlap=0).chunk(current_text)
            
        separator = remaining_separators[0]
        next_separators = remaining_separators[1:]
        
        # Tách chuỗi theo separator hiện tại
        if separator == "":
            splits = list(current_text)
        else:
            splits = current_text.split(separator)
            
        # Gom các mảnh nhỏ lại sao cho không vượt quá chunk_size
        merged_chunks = []
        current_chunk = ""
        
        for piece in splits:
            # Chiều dài dự kiến nếu ghép thêm piece
            expected_len = len(current_chunk) + len(piece) + (len(separator) if current_chunk else 0)
            
            if expected_len <= self.chunk_size:
                current_chunk += (separator if current_chunk else "") + piece
            else:
                if current_chunk:
                    merged_chunks.append(current_chunk)
                current_chunk = piece
                
        if current_chunk:
            merged_chunks.append(current_chunk)
            
        # Đệ quy: Xử lý tiếp các mảnh vẫn còn vượt quá chunk_size
        final_chunks = []
        for c in merged_chunks:
            if len(c) > self.chunk_size:
                final_chunks.extend(self._split(c, next_separators))
            else:
                final_chunks.append(c)
                
        return final_chunks


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def compute_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """
    Compute cosine similarity between two vectors.
    """
    mag_a = math.sqrt(sum(x * x for x in vec_a))
    mag_b = math.sqrt(sum(y * y for y in vec_b))
    
    # Zero-magnitude guard
    if mag_a == 0 or mag_b == 0:
        return 0.0
        
    return _dot(vec_a, vec_b) / (mag_a * mag_b)


class ChunkingStrategyComparator:
    """Run all built-in chunking strategies and compare their results."""

    def compare(self, text: str, chunk_size: int = 200) -> dict:
        strategies = {
            "fixed_size": FixedSizeChunker(chunk_size=chunk_size),
            "by_sentences": SentenceChunker(),
            "recursive": RecursiveChunker(chunk_size=chunk_size)
        }
        
        results = {}
        for name, chunker in strategies.items():
            chunks = chunker.chunk(text)
            count = len(chunks)
            avg_len = sum(len(c) for c in chunks) / count if count > 0 else 0
            results[name] = {
                "count": count,
                "avg_length": round(avg_len, 2),
                "chunks": chunks  # Bổ sung dòng này để pass test
            }
            
        return results