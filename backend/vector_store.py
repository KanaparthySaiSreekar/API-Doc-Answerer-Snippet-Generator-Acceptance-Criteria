import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any
import hashlib
from config import settings


class VectorStore:
    """Vector store for semantic search using ChromaDB"""

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.vector_store_path,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        self.collection = self.client.get_or_create_collection(
            name="api_docs",
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, doc_id: int, chunks: List[Dict[str, str]]):
        """Add document chunks to vector store"""
        ids = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            # Create unique ID
            chunk_id = f"doc_{doc_id}_chunk_{i}"
            ids.append(chunk_id)
            documents.append(chunk["content"])
            metadatas.append({
                "doc_id": doc_id,
                "section": chunk["section"],
                **chunk.get("metadata", {})
            })

        if documents:
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )

    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant documents"""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )

        # Format results
        formatted_results = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                formatted_results.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0
                })

        return formatted_results

    def delete_document(self, doc_id: int):
        """Delete all chunks for a document"""
        # Get all IDs for this document
        results = self.collection.get(
            where={"doc_id": doc_id}
        )

        if results["ids"]:
            self.collection.delete(ids=results["ids"])

    def reset(self):
        """Reset the entire vector store"""
        self.client.reset()
        self.collection = self.client.get_or_create_collection(
            name="api_docs",
            metadata={"hnsw:space": "cosine"}
        )


# Global instance
vector_store = VectorStore()
