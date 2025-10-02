"""Memory Management Module for Short-term and Long-term Memory"""

import uuid
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from config import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    MAX_SHORT_TERM_MESSAGES,
    LONG_TERM_RETRIEVAL_COUNT
)


class MemoryManager:
    """Manages both short-term (session) and long-term (persistent) memory"""

    def __init__(self, session_id: str = None):
        """
        Initialize memory manager

        Args:
            session_id: Unique identifier for the current session
        """
        self.session_id = session_id or str(uuid.uuid4())

        # Initialize ChromaDB for long-term memory
        self.chroma_client = chromadb.PersistentClient(
            path=CHROMA_DB_PATH,
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(name=COLLECTION_NAME)
        except:
            self.collection = self.chroma_client.create_collection(
                name=COLLECTION_NAME,
                metadata={"description": "Research Assistant Long-term Memory"}
            )

        # Short-term memory (in-memory for current session)
        self.short_term_memory: List[BaseMessage] = []

    def add_to_short_term(self, message: BaseMessage):
        """Add message to short-term memory with size limit"""
        self.short_term_memory.append(message)

        # Keep only recent messages
        if len(self.short_term_memory) > MAX_SHORT_TERM_MESSAGES:
            self.short_term_memory = self.short_term_memory[-MAX_SHORT_TERM_MESSAGES:]

    def get_short_term_memory(self) -> List[BaseMessage]:
        """Retrieve all short-term memory for current session"""
        return self.short_term_memory

    def clear_short_term_memory(self):
        """Clear short-term memory (end of session)"""
        self.short_term_memory = []

    def store_document_chunks(self, chunks: List[Dict], document_id: str):
        """
        Store PDF chunks in long-term memory

        Args:
            chunks: List of chunk dictionaries with text and metadata
            document_id: Unique identifier for the document
        """
        if not chunks:
            return

        documents = [chunk["text"] for chunk in chunks]
        metadatas = []
        ids = []

        for i, chunk in enumerate(chunks):
            metadata = chunk.get("metadata", {})
            metadata.update({
                "document_id": document_id,
                "session_id": self.session_id,
                "type": "document_chunk"
            })
            metadatas.append(metadata)
            ids.append(f"{document_id}_chunk_{i}")

        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

    def store_conversation_insight(self, insight: str, metadata: Dict = None):
        """
        Store important insights from conversations in long-term memory

        Args:
            insight: The insight text to store
            metadata: Additional metadata
        """
        insight_id = f"insight_{self.session_id}_{uuid.uuid4()}"

        meta = metadata or {}
        meta.update({
            "session_id": self.session_id,
            "type": "conversation_insight"
        })

        self.collection.add(
            documents=[insight],
            metadatas=[meta],
            ids=[insight_id]
        )

    def retrieve_relevant_context(
        self,
        query: str,
        n_results: int = LONG_TERM_RETRIEVAL_COUNT,
        filter_by_document: str = None
    ) -> List[Dict]:
        """
        Retrieve relevant context from long-term memory

        Args:
            query: The query to search for
            n_results: Number of results to retrieve
            filter_by_document: Optional document_id to filter results

        Returns:
            List of relevant documents with metadata
        """
        try:
            # Check if collection is empty
            if self.collection.count() == 0:
                return []

            where_filter = None
            if filter_by_document:
                where_filter = {"document_id": filter_by_document}

            results = self.collection.query(
                query_texts=[query],
                n_results=min(n_results, self.collection.count()),
                where=where_filter
            )

            if not results or not results["documents"]:
                return []

            # Format results
            context_items = []
            for i, doc in enumerate(results["documents"][0]):
                context_items.append({
                    "text": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results.get("distances") else None
                })

            return context_items

        except Exception as e:
            print(f"Error retrieving context: {str(e)}")
            return []

    def get_document_summary(self, document_id: str) -> Optional[str]:
        """
        Retrieve summary for a specific document from long-term memory

        Args:
            document_id: The document identifier

        Returns:
            Summary text if available
        """
        try:
            results = self.collection.get(
                where={
                    "document_id": document_id,
                    "type": "document_summary"
                }
            )

            if results and results["documents"]:
                return results["documents"][0]

            return None

        except Exception as e:
            print(f"Error retrieving summary: {str(e)}")
            return None

    def store_document_summary(self, document_id: str, summary: str):
        """
        Store document summary in long-term memory

        Args:
            document_id: The document identifier
            summary: The summary text
        """
        summary_id = f"{document_id}_summary"

        metadata = {
            "document_id": document_id,
            "session_id": self.session_id,
            "type": "document_summary"
        }

        # Check if summary already exists
        try:
            existing = self.collection.get(ids=[summary_id])
            if existing and existing["ids"]:
                # Update existing summary
                self.collection.update(
                    ids=[summary_id],
                    documents=[summary],
                    metadatas=[metadata]
                )
                return
        except:
            pass

        # Add new summary
        self.collection.add(
            documents=[summary],
            metadatas=[metadata],
            ids=[summary_id]
        )

    def list_documents(self) -> List[str]:
        """Get list of all document IDs in long-term memory"""
        try:
            results = self.collection.get()
            if not results or not results["metadatas"]:
                return []

            document_ids = set()
            for metadata in results["metadatas"]:
                if "document_id" in metadata:
                    document_ids.add(metadata["document_id"])

            return sorted(list(document_ids))

        except Exception as e:
            print(f"Error listing documents: {str(e)}")
            return []

    def get_session_id(self) -> str:
        """Get current session ID"""
        return self.session_id

    def get_memory_stats(self) -> Dict:
        """Get statistics about memory usage"""
        return {
            "session_id": self.session_id,
            "short_term_messages": len(self.short_term_memory),
            "long_term_items": self.collection.count(),
            "documents_stored": len(self.list_documents())
        }
