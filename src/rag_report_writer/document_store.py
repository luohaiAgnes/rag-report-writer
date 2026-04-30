from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


TOKEN_PATTERN = re.compile(r"[\u4e00-\u9fff]|[a-zA-Z0-9_]+")


@dataclass(frozen=True)
class DocumentChunk:
    source: str
    title: str
    content: str


@dataclass(frozen=True)
class RetrievedChunk:
    chunk: DocumentChunk
    score: float


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


class KnowledgeBase:
    def __init__(self, directory: Path, chunk_size: int = 420, chunk_overlap: int = 80):
        self.directory = directory
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.chunks = self._load_chunks()
        self._doc_freq = self._build_doc_freq()
        self._avg_len = self._average_length()

    def search(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        query_tokens = tokenize(query)
        if not query_tokens:
            return []

        results: list[RetrievedChunk] = []
        for chunk in self.chunks:
            score = self._bm25_score(query_tokens, tokenize(chunk.content))
            if score > 0:
                results.append(RetrievedChunk(chunk=chunk, score=score))
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]

    def _load_chunks(self) -> list[DocumentChunk]:
        if not self.directory.exists():
            raise FileNotFoundError(f"Knowledge base directory not found: {self.directory}")

        chunks: list[DocumentChunk] = []
        for path in sorted(self.directory.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            title = self._extract_title(text, path.stem)
            for part in self._split_text(text):
                chunks.append(DocumentChunk(source=path.name, title=title, content=part))
        return chunks

    def _split_text(self, text: str) -> list[str]:
        compact = re.sub(r"\s+", " ", text).strip()
        if len(compact) <= self.chunk_size:
            return [compact]

        chunks = []
        step = max(1, self.chunk_size - self.chunk_overlap)
        for start in range(0, len(compact), step):
            part = compact[start : start + self.chunk_size].strip()
            if part:
                chunks.append(part)
            if start + self.chunk_size >= len(compact):
                break
        return chunks

    def _build_doc_freq(self) -> dict[str, int]:
        freq: defaultdict[str, int] = defaultdict(int)
        for chunk in self.chunks:
            for token in set(tokenize(chunk.content)):
                freq[token] += 1
        return dict(freq)

    def _average_length(self) -> float:
        if not self.chunks:
            return 1.0
        return sum(len(tokenize(chunk.content)) for chunk in self.chunks) / len(self.chunks)

    def _bm25_score(self, query_tokens: list[str], doc_tokens: list[str]) -> float:
        if not doc_tokens:
            return 0.0

        token_counts = Counter(doc_tokens)
        total_docs = max(1, len(self.chunks))
        k1 = 1.5
        b = 0.75
        score = 0.0
        doc_len = len(doc_tokens)

        for token in query_tokens:
            df = self._doc_freq.get(token, 0)
            if df == 0:
                continue
            idf = math.log(1 + (total_docs - df + 0.5) / (df + 0.5))
            tf = token_counts[token]
            numerator = tf * (k1 + 1)
            denominator = tf + k1 * (1 - b + b * doc_len / self._avg_len)
            score += idf * numerator / denominator
        return score

    @staticmethod
    def _extract_title(text: str, fallback: str) -> str:
        for line in text.splitlines():
            if line.startswith("# "):
                return line.removeprefix("# ").strip()
        return fallback
