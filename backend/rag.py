"""
RAG (Retrieval-Augmented Generation) pipeline using ChromaDB.
Stores email summaries as vector embeddings for contextual memory retrieval.
"""

import os
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")


class RAGPipeline:
    """
    Vector memory store for email context.
    Uses ChromaDB with sentence-transformers embeddings.
    """

    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.client.get_or_create_collection(
            name="email_memory",
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )
        print(f"[RAG] ChromaDB initialized. Collection size: {self.collection.count()}")

    def store(self, email_id: str, content: str, metadata: Optional[Dict] = None) -> bool:
        """
        Store an email summary in vector memory.

        Args:
            email_id: Unique identifier for the email
            content: Text content to embed and store
            metadata: Optional metadata (sender, subject, timestamp)

        Returns:
            True if stored successfully
        """
        try:
            self.collection.upsert(
                ids=[email_id],
                documents=[content],
                metadatas=[metadata or {}]
            )
            print(f"[RAG] Stored email {email_id} in memory")
            return True
        except Exception as e:
            print(f"[RAG] Error storing email: {e}")
            return False

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Search memory for similar emails using semantic similarity.

        Args:
            query: Natural language search query
            top_k: Number of results to return

        Returns:
            List of matching documents with metadata and distance scores
        """
        try:
            if self.collection.count() == 0:
                return []

            results = self.collection.query(
                query_texts=[query],
                n_results=min(top_k, self.collection.count()),
                include=["documents", "metadatas", "distances"]
            )

            output = []
            for i, doc in enumerate(results["documents"][0]):
                output.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i],
                    "similarity": round(1 - results["distances"][0][i], 3)
                })

            print(f"[RAG] Found {len(output)} results for query: '{query}'")
            return output

        except Exception as e:
            print(f"[RAG] Search error: {e}")
            return []

    def get_count(self) -> int:
        """Return total number of stored emails."""
        return self.collection.count()

    def delete(self, email_id: str) -> bool:
        """Delete an email from memory by ID."""
        try:
            self.collection.delete(ids=[email_id])
            return True
        except Exception as e:
            print(f"[RAG] Delete error: {e}")
            return False


# Singleton instance
_rag_instance: Optional[RAGPipeline] = None


def get_rag() -> RAGPipeline:
    """Get or create RAG pipeline singleton."""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGPipeline()
    return _rag_instance
