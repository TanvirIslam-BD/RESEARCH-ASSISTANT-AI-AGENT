"""Enhanced Research Agent with Multi-Document Cross-Referencing"""

from typing import List, Dict, Tuple
from research_agent import ResearchAssistantAgent
from langchain_core.messages import HumanMessage


class MultiDocumentResearchAgent(ResearchAssistantAgent):
    """Extended agent with multi-document analysis and cross-referencing capabilities"""

    def cross_reference_query(self, question: str, document_ids: List[str] = None) -> Dict:
        """
        Query across multiple documents and cross-reference information

        Args:
            question: The question to ask
            document_ids: Optional list of specific documents to search

        Returns:
            Dictionary with cross-referenced results
        """
        if not document_ids:
            document_ids = self.list_documents()

        if not document_ids:
            return {
                "answer": "No documents available for cross-referencing.",
                "sources": []
            }

        # Retrieve context from each document
        all_sources = []
        for doc_id in document_ids:
            context_items = self.memory_manager.retrieve_relevant_context(
                query=question,
                n_results=3,
                filter_by_document=doc_id
            )

            for item in context_items:
                all_sources.append({
                    "document_id": doc_id,
                    "document_name": item["metadata"].get("document_name", doc_id),
                    "text": item["text"],
                    "chunk_index": item["metadata"].get("chunk_index", 0)
                })

        if not all_sources:
            return {
                "answer": "No relevant information found across the documents.",
                "sources": []
            }

        # Build cross-reference context
        context_by_doc = {}
        for source in all_sources:
            doc_name = source["document_name"]
            if doc_name not in context_by_doc:
                context_by_doc[doc_name] = []
            context_by_doc[doc_name].append(source["text"])

        # Format context for LLM
        formatted_context = ""
        for doc_name, texts in context_by_doc.items():
            formatted_context += f"\n\n=== From {doc_name} ===\n"
            formatted_context += "\n\n".join(texts)

        # Generate cross-referenced answer
        cross_ref_prompt = f"""You are analyzing multiple documents to answer a question.
Please synthesize information from all sources and identify:
1. Common themes across documents
2. Contradictions or differences
3. Complementary information

Question: {question}

Information from multiple documents:
{formatted_context}

Provide a comprehensive answer that cross-references the sources."""

        response = self.llm.invoke([HumanMessage(content=cross_ref_prompt)])

        # Update short-term memory
        self.memory_manager.add_to_short_term(HumanMessage(content=question))
        self.memory_manager.add_to_short_term(response)

        return {
            "answer": response.content,
            "sources": all_sources,
            "documents_referenced": list(context_by_doc.keys())
        }

    def compare_documents(self, document_ids: List[str], aspect: str = None) -> str:
        """
        Compare multiple documents on a specific aspect

        Args:
            document_ids: List of document IDs to compare
            aspect: Optional specific aspect to compare (e.g., "methodology", "conclusions")

        Returns:
            Comparison analysis
        """
        if len(document_ids) < 2:
            return "Need at least 2 documents to compare."

        # Get summaries for each document
        summaries = {}
        for doc_id in document_ids:
            summary = self.generate_summary(doc_id)
            summaries[doc_id] = summary

        # Build comparison prompt
        comparison_text = "Documents to compare:\n\n"
        for doc_id, summary in summaries.items():
            comparison_text += f"Document: {doc_id}\n{summary}\n\n"

        aspect_instruction = f" focusing on: {aspect}" if aspect else ""

        comparison_prompt = f"""Compare the following documents{aspect_instruction}.

Provide:
1. Similarities between documents
2. Key differences
3. Unique contributions of each document
4. Overall synthesis

{comparison_text}

Comparison:"""

        response = self.llm.invoke([HumanMessage(content=comparison_prompt)])

        # Store as insight
        self.memory_manager.store_conversation_insight(
            insight=response.content,
            metadata={
                "type": "document_comparison",
                "documents": document_ids,
                "aspect": aspect
            }
        )

        return response.content

    def find_related_information(self, topic: str, top_k: int = 5) -> List[Dict]:
        """
        Find information related to a topic across all documents

        Args:
            topic: The topic to search for
            top_k: Number of results to return

        Returns:
            List of related information with sources
        """
        all_results = self.memory_manager.retrieve_relevant_context(
            query=topic,
            n_results=top_k
        )

        formatted_results = []
        for result in all_results:
            formatted_results.append({
                "document": result["metadata"].get("document_name", "Unknown"),
                "document_id": result["metadata"].get("document_id", "Unknown"),
                "chunk_index": result["metadata"].get("chunk_index", 0),
                "content": result["text"],
                "relevance_score": 1 - result["distance"] if result.get("distance") else None
            })

        return formatted_results

    def generate_comprehensive_report(self, topic: str, document_ids: List[str] = None) -> str:
        """
        Generate a comprehensive report on a topic from multiple documents

        Args:
            topic: The topic for the report
            document_ids: Optional list of specific documents to include

        Returns:
            Comprehensive report text
        """
        # Cross-reference information
        cross_ref_result = self.cross_reference_query(topic, document_ids)

        # Find additional related information
        related_info = self.find_related_information(topic, top_k=10)

        # Build report
        report_prompt = f"""Generate a comprehensive research report on the topic: "{topic}"

Use the following cross-referenced information and related findings:

CROSS-REFERENCED ANALYSIS:
{cross_ref_result['answer']}

ADDITIONAL RELEVANT INFORMATION:
{chr(10).join([f"- {info['content'][:200]}..." for info in related_info[:5]])}

Create a structured report with:
1. Executive Summary
2. Key Findings
3. Detailed Analysis
4. Conclusions
5. Sources Used

Report:"""

        response = self.llm.invoke([HumanMessage(content=report_prompt)])

        # Store report as insight
        self.memory_manager.store_conversation_insight(
            insight=response.content,
            metadata={
                "type": "comprehensive_report",
                "topic": topic,
                "documents": document_ids or "all"
            }
        )

        return response.content

    def get_document_statistics(self) -> Dict:
        """Get statistics about all documents"""
        documents = self.list_documents()

        stats = {
            "total_documents": len(documents),
            "documents": []
        }

        for doc_id in documents:
            # Get all chunks for this document
            chunks = self.memory_manager.retrieve_relevant_context(
                query="",
                n_results=1000,
                filter_by_document=doc_id
            )

            # Get summary if available
            summary = self.memory_manager.get_document_summary(doc_id)

            stats["documents"].append({
                "document_id": doc_id,
                "chunk_count": len(chunks),
                "has_summary": summary is not None
            })

        return stats
