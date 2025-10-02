"""Research Assistant AI Agent with LangGraph Integration"""

import uuid
from typing import TypedDict, Annotated, List, Dict, Optional
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages

from memory_manager import MemoryManager
from pdf_processor import PDFProcessor
from config import GROQ_API_KEY, LLM_MODEL


class AgentState(TypedDict):
    """State definition for the research agent"""
    messages: Annotated[List[BaseMessage], add_messages]
    session_id: str
    current_document: Optional[str]
    context: str
    last_query: str


class ResearchAssistantAgent:
    """AI Research Assistant with short-term and long-term memory"""

    def __init__(self, session_id: str = None):
        """
        Initialize the research assistant agent

        Args:
            session_id: Optional session ID for memory persistence
        """
        self.session_id = session_id or str(uuid.uuid4())

        # Initialize components
        self.llm = ChatGroq(
            model=LLM_MODEL,
            groq_api_key=GROQ_API_KEY,
            temperature=0.3
        )
        self.memory_manager = MemoryManager(session_id=self.session_id)
        self.pdf_processor = PDFProcessor()

        # Initialize LangGraph
        self.checkpointer = MemorySaver()
        self.graph = self._build_graph()

    def _retrieve_context_node(self, state: AgentState) -> AgentState:
        """Node: Retrieve relevant context from long-term memory"""
        if not state.get("messages"):
            return state

        # Get last user message
        last_message = state["messages"][-1]
        if isinstance(last_message, HumanMessage):
            query = last_message.content

            # Retrieve relevant context from long-term memory
            context_items = self.memory_manager.retrieve_relevant_context(
                query=query,
                filter_by_document=state.get("current_document")
            )

            # Format context
            if context_items:
                context_text = "\n\n".join([
                    f"[Source: {item['metadata'].get('document_name', 'Unknown')} - "
                    f"Chunk {item['metadata'].get('chunk_index', '?')}]\n{item['text']}"
                    for item in context_items
                ])
            else:
                context_text = "No relevant context found in long-term memory."

            return {
                **state,
                "context": context_text,
                "last_query": query
            }

        return state

    def _generate_response_node(self, state: AgentState) -> AgentState:
        """Node: Generate response using LLM with context"""
        # Build system prompt
        system_prompt = """You are a helpful Research Assistant AI. Your role is to answer questions about documents accurately and helpfully.

When answering:
1. Use the provided context from documents to answer questions
2. If the context doesn't contain relevant information, say so clearly
3. Cite sources when possible (mention document name and chunk)
4. Be concise but thorough
5. If you're unsure, acknowledge it

Context from documents:
{context}

Remember: You have access to both the current conversation and previously stored knowledge."""

        # Prepare messages for LLM
        system_msg = SystemMessage(content=system_prompt.format(context=state.get("context", "")))

        # Get short-term memory (conversation history)
        short_term_messages = self.memory_manager.get_short_term_memory()

        # Combine with current messages
        all_messages = [system_msg] + short_term_messages + state["messages"]

        # Generate response
        response = self.llm.invoke(all_messages)

        # Update short-term memory
        if state["messages"]:
            self.memory_manager.add_to_short_term(state["messages"][-1])
        self.memory_manager.add_to_short_term(response)

        return {
            **state,
            "messages": [response]
        }

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        builder = StateGraph(AgentState)

        # Add nodes
        builder.add_node("retrieve_context", self._retrieve_context_node)
        builder.add_node("generate_response", self._generate_response_node)

        # Add edges
        builder.add_edge(START, "retrieve_context")
        builder.add_edge("retrieve_context", "generate_response")
        builder.add_edge("generate_response", END)

        # Compile graph
        return builder.compile(checkpointer=self.checkpointer)

    def upload_pdf(self, pdf_path: str, document_name: str = None) -> Dict:
        """
        Upload and process a PDF document

        Args:
            pdf_path: Path to the PDF file
            document_name: Optional custom name for the document

        Returns:
            Dictionary with processing results
        """
        try:
            # Generate document ID
            document_id = document_name or f"doc_{uuid.uuid4()}"

            # Process PDF
            chunks = self.pdf_processor.process_pdf(pdf_path, document_name)

            # Store chunks in long-term memory
            self.memory_manager.store_document_chunks(chunks, document_id)

            return {
                "success": True,
                "document_id": document_id,
                "chunks_count": len(chunks),
                "message": f"Successfully processed {len(chunks)} chunks from {document_name or pdf_path}"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to process PDF: {str(e)}"
            }

    def query(self, question: str, document_id: str = None) -> str:
        """
        Ask a question to the research assistant

        Args:
            question: The question to ask
            document_id: Optional document ID to focus the query on

        Returns:
            The agent's response
        """
        # Prepare state
        initial_state = {
            "messages": [HumanMessage(content=question)],
            "session_id": self.session_id,
            "current_document": document_id,
            "context": "",
            "last_query": question
        }

        # Configure graph execution
        config = {"configurable": {"thread_id": self.session_id}}

        # Run graph
        result = self.graph.invoke(initial_state, config)

        # Extract response
        if result["messages"]:
            return result["messages"][-1].content

        return "Sorry, I couldn't generate a response."

    def generate_summary(self, document_id: str) -> str:
        """
        Generate a summary of a document

        Args:
            document_id: The document identifier

        Returns:
            Summary text
        """
        # Check if summary already exists
        existing_summary = self.memory_manager.get_document_summary(document_id)
        if existing_summary:
            return existing_summary

        # Retrieve all chunks for the document
        context_items = self.memory_manager.retrieve_relevant_context(
            query="summary overview main points key findings",
            n_results=10,
            filter_by_document=document_id
        )

        if not context_items:
            return "Document not found or no content available."

        # Combine chunks
        combined_text = "\n\n".join([item["text"] for item in context_items])

        # Generate summary
        summary_prompt = f"""Please provide a comprehensive summary of the following document excerpts.
Include:
1. Main topic/purpose
2. Key findings or arguments
3. Important conclusions

Document excerpts:
{combined_text}

Summary:"""

        response = self.llm.invoke([HumanMessage(content=summary_prompt)])
        summary = response.content

        # Store summary in long-term memory
        self.memory_manager.store_document_summary(document_id, summary)

        return summary

    def list_documents(self) -> List[str]:
        """Get list of all uploaded documents"""
        return self.memory_manager.list_documents()

    def get_memory_stats(self) -> Dict:
        """Get statistics about memory usage"""
        return self.memory_manager.get_memory_stats()

    def clear_session(self):
        """Clear short-term memory (end session)"""
        self.memory_manager.clear_short_term_memory()

    def get_session_id(self) -> str:
        """Get current session ID"""
        return self.session_id