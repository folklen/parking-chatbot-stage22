from app.guardrails import Guardrails
from app.knowledge_base import InMemoryRetriever, KnowledgeBaseService


def test_similarity_search_returns_relevant_document():
    retriever = InMemoryRetriever(["working hours 06:00 23:00", "price 3 EUR"])
    result = retriever.similarity_search("working hours", k=1)
    assert result == ["working hours 06:00 23:00"]


def test_sensitive_context_is_filtered_out():
    retriever = InMemoryRetriever(["working hours 06:00 23:00", "secret token ABC123456"])
    service = KnowledgeBaseService(retriever, Guardrails())
    result = service.retrieve_safe_context("token", k=2)
    assert "secret token ABC123456" not in result
