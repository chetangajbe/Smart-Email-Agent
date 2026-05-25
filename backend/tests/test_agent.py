"""
Tests for the Smart Email Assistant Agent.
Run with: pytest tests/ -v
"""

import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models import Email, ToolCall, AgentResponse
from rag import RAGPipeline
from tools import AGENT_TOOLS, SYSTEM_PROMPT


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_email():
    return Email(
        id="test_email_001",
        sender="test@example.com",
        subject="Test Email Subject",
        body="This is a test email body for unit testing purposes.",
        timestamp="2024-05-23T10:00:00Z"
    )


@pytest.fixture
def rag_pipeline(tmp_path):
    """RAG pipeline with a temp directory for isolation."""
    pipeline = RAGPipeline.__new__(RAGPipeline)
    import chromadb
    from chromadb.utils import embedding_functions
    pipeline.client = chromadb.EphemeralClient()
    pipeline.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    pipeline.collection = pipeline.client.get_or_create_collection(
        name="test_email_memory",
        embedding_function=pipeline.embedding_fn
    )
    return pipeline


# ─── RAG Pipeline Tests ───────────────────────────────────────────────────────

class TestRAGPipeline:

    def test_store_email(self, rag_pipeline):
        """Test storing an email in vector memory."""
        success = rag_pipeline.store(
            email_id="test_001",
            content="Project status update needed for Q3 migration",
            metadata={"sender": "manager@company.com", "subject": "Q3 Update"}
        )
        assert success is True
        assert rag_pipeline.get_count() == 1

    def test_search_returns_results(self, rag_pipeline):
        """Test semantic search returns relevant results."""
        rag_pipeline.store("test_001", "Q3 project status update needed", {"subject": "Q3 Update"})
        rag_pipeline.store("test_002", "API integration failure causing 500 errors", {"subject": "API Issue"})

        results = rag_pipeline.search("project update status", top_k=2)
        assert len(results) > 0
        assert "content" in results[0]
        assert "similarity" in results[0]

    def test_search_empty_memory(self, rag_pipeline):
        """Test search on empty collection returns empty list."""
        results = rag_pipeline.search("anything")
        assert results == []

    def test_store_and_retrieve(self, rag_pipeline):
        """Test that stored content is retrievable."""
        content = "Urgent API error blocking production deployment"
        rag_pipeline.store("urgent_001", content, {"urgency": "HIGH"})

        results = rag_pipeline.search("production API error", top_k=1)
        assert len(results) == 1
        assert results[0]["similarity"] > 0.5

    def test_upsert_updates_existing(self, rag_pipeline):
        """Test that storing same ID updates rather than duplicates."""
        rag_pipeline.store("dup_001", "Original content", {})
        rag_pipeline.store("dup_001", "Updated content", {})
        assert rag_pipeline.get_count() == 1

    def test_delete_email(self, rag_pipeline):
        """Test deleting an email from memory."""
        rag_pipeline.store("del_001", "Email to delete", {})
        assert rag_pipeline.get_count() == 1
        success = rag_pipeline.delete("del_001")
        assert success is True
        assert rag_pipeline.get_count() == 0


# ─── Tool Definition Tests ────────────────────────────────────────────────────

class TestToolDefinitions:

    def test_all_tools_present(self):
        """Test all required agent tools are defined."""
        tool_names = [t["name"] for t in AGENT_TOOLS]
        assert "read_email" in tool_names
        assert "search_memory" in tool_names
        assert "draft_reply" in tool_names
        assert "analyze_sentiment" in tool_names

    def test_tool_schemas_valid(self):
        """Test each tool has required schema fields."""
        for tool in AGENT_TOOLS:
            assert "name" in tool
            assert "description" in tool
            assert "input_schema" in tool
            assert tool["input_schema"]["type"] == "object"

    def test_system_prompt_not_empty(self):
        """Test system prompt is defined."""
        assert len(SYSTEM_PROMPT) > 50


# ─── Model Tests ─────────────────────────────────────────────────────────────

class TestModels:

    def test_email_model(self, sample_email):
        """Test Email model validation."""
        assert sample_email.id == "test_email_001"
        assert sample_email.sender == "test@example.com"

    def test_agent_response_model(self):
        """Test AgentResponse model."""
        response = AgentResponse(
            email_id="test_001",
            reasoning="Analyzed email and drafted reply",
            tool_calls=[],
            draft_reply="Dear User, Thank you for your email.",
            confidence=0.9
        )
        assert response.confidence == 0.9
        assert len(response.tool_calls) == 0

    def test_tool_call_model(self):
        """Test ToolCall model."""
        tc = ToolCall(
            tool_name="read_email",
            input={"email_id": "test_001"},
            output="Email content here"
        )
        assert tc.tool_name == "read_email"
