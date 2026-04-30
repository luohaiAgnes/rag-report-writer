from pathlib import Path

from rag_report_writer.document_store import KnowledgeBase, tokenize


def test_tokenize_keeps_chinese_and_english_terms():
    tokens = tokenize("RAG 检索增强生成")
    assert "rag" in tokens
    assert "检" in tokens


def test_search_returns_relevant_chunks():
    kb = KnowledgeBase(Path("data/knowledge_base"))
    results = kb.search("RAG 内容生产 风格控制", top_k=3)
    assert results
    assert any("RAG" in item.chunk.content for item in results)
