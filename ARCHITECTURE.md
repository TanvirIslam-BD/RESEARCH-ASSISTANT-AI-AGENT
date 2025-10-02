# Research Assistant Agent - Architecture Documentation

## Overview

This document provides a detailed technical explanation of the Research Assistant AI Agent architecture, memory design, and implementation decisions.

## System Architecture

### High-Level Design

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                            │
│              (Jupyter Notebook / Python Scripts)                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   ResearchAssistantAgent                         │
│  ┌────────────────────────────────────────────────────────┐    │
│  │              LangGraph Workflow Engine                  │    │
│  │  ┌──────────────┐         ┌──────────────────┐        │    │
│  │  │ Retrieve     │────────▶│  Generate        │        │    │
│  │  │ Context Node │         │  Response Node   │        │    │
│  │  └──────────────┘         └──────────────────┘        │    │
│  └────────────────────────────────────────────────────────┘    │
│                             │                                    │
│                             ▼                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Memory Manager (Dual System)                │   │
│  │  ┌──────────────────┐      ┌──────────────────────┐   │   │
│  │  │ Short-term       │      │ Long-term Memory     │   │   │
│  │  │ Memory           │      │ (ChromaDB)           │   │   │
│  │  │ (In-Memory List) │      │ - Vector Store       │   │   │
│  │  │ - Max 20 msgs    │      │ - Persistent         │   │   │
│  │  │ - Session scoped │      │ - Semantic Search    │   │   │
│  │  └──────────────────┘      └──────────────────────┘   │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              PDF Processor                               │   │
│  │  - Text Extraction (PyPDF)                              │   │
│  │  - Intelligent Chunking (Sentence-based)                │   │
│  │  - Token Counting (tiktoken)                            │   │
│  │  - Metadata Attachment                                  │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              LLM Integration (Groq)                      │   │
│  │  - Model: Llama 3.3 70B                                 │   │
│  │  - Temperature: 0.3                                     │   │
│  │  - Context-aware generation                             │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    External Services                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │ Groq API     │    │ ChromaDB     │    │ File System  │      │
│  │ (LLM)        │    │ (Vector DB)  │    │ (PDFs)       │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. PDF Processor (`pdf_processor.py`)

**Purpose**: Extract and chunk text from PDF documents for efficient storage and retrieval.

**Key Algorithms**:

#### Text Extraction
```python
def extract_text_from_pdf(pdf_path: str) -> str
    Input: Path to PDF file
    Process:
        1. Open PDF with PyPDF reader
        2. Iterate through all pages
        3. Extract text from each page
        4. Concatenate with newlines
    Output: Complete text content
```

#### Intelligent Chunking Strategy
```python
def chunk_text(text: str, metadata: Dict) -> List[Dict]
    Input: Text and metadata
    Process:
        1. Split text into sentences (by '. ')
        2. For each sentence:
            a. Count tokens using tiktoken
            b. If sentence > chunk_size:
                - Split by words
                - Create sub-chunks
            c. Accumulate sentences until chunk_size
            d. When full:
                - Save current chunk
                - Keep last N sentences for overlap
        3. Attach metadata to each chunk
    Output: List of chunks with metadata

    Optimization:
        - Sentence-based: Natural semantic boundaries
        - Overlap: Maintains context across chunks
        - Token-aware: Respects LLM context limits
```

**Configuration**:
- `CHUNK_SIZE = 1000`: Maximum tokens per chunk
- `CHUNK_OVERLAP = 200`: Overlap tokens between chunks
- Encoding: `cl100k_base` (GPT-4 tokenizer)

### 2. Memory Manager (`memory_manager.py`)

**Purpose**: Manage dual memory system with short-term and long-term storage.

#### Memory Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Memory Manager                          │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  SHORT-TERM MEMORY (Session)                                 │
│  ┌───────────────────────────────────────────────────┐      │
│  │ List[BaseMessage]                                  │      │
│  │ - HumanMessage                                     │      │
│  │ - AIMessage                                        │      │
│  │ Max Size: 20 messages                              │      │
│  │ FIFO eviction                                      │      │
│  └───────────────────────────────────────────────────┘      │
│                                                               │
│  LONG-TERM MEMORY (ChromaDB)                                 │
│  ┌───────────────────────────────────────────────────┐      │
│  │ Collection: "research_assistant_memory"            │      │
│  │                                                     │      │
│  │ Document Types:                                    │      │
│  │  1. document_chunk                                 │      │
│  │     - ID: {doc_id}_chunk_{i}                      │      │
│  │     - Metadata: doc_id, session_id, chunk_index   │      │
│  │                                                     │      │
│  │  2. document_summary                               │      │
│  │     - ID: {doc_id}_summary                        │      │
│  │     - Cached summaries                             │      │
│  │                                                     │      │
│  │  3. conversation_insight                           │      │
│  │     - ID: insight_{session}_{uuid}                │      │
│  │     - Important conversation points                │      │
│  │                                                     │      │
│  │ Search: Vector similarity (cosine)                 │      │
│  │ Filtering: Metadata-based (where clause)           │      │
│  └───────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

#### Key Operations

**Storage Operations**:
```python
store_document_chunks(chunks, document_id)
    For each chunk:
        ID = f"{document_id}_chunk_{index}"
        Metadata = {
            document_id: str,
            session_id: str,
            chunk_index: int,
            total_chunks: int,
            type: "document_chunk"
        }
    ChromaDB.add(documents, metadatas, ids)

store_document_summary(document_id, summary)
    Check if exists → Update
    Else → Add new
    ID = f"{document_id}_summary"
    Enables summary caching
```

**Retrieval Operations**:
```python
retrieve_relevant_context(query, n_results, filter_by_document)
    Process:
        1. Embed query using ChromaDB embedding function
        2. Perform vector similarity search
        3. Apply metadata filters if specified
        4. Rank by distance (lower = more similar)
        5. Return top N results with metadata

    Returns: List[{text, metadata, distance}]
```

**Memory Lifecycle**:
```python
Session Start:
    1. Initialize with session_id
    2. Connect to persistent ChromaDB
    3. Short-term memory = empty list

During Operation:
    1. Add messages to short-term (FIFO)
    2. Store documents in long-term
    3. Retrieve context via vector search

Session End:
    1. clear_short_term_memory()
    2. Long-term memory persists
    3. Next session with same ID → full access
```

### 3. Research Agent (`research_agent.py`)

**Purpose**: Core LangGraph agent orchestrating the research workflow.

#### State Definition

```python
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    session_id: str
    current_document: Optional[str]
    context: str
    last_query: str
```

**State Fields**:
- `messages`: Conversation messages (managed by LangGraph)
- `session_id`: Session identifier for memory persistence
- `current_document`: Optional filter for document-specific queries
- `context`: Retrieved context from long-term memory
- `last_query`: Most recent user query

#### LangGraph Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    Agent Execution Flow                      │
└─────────────────────────────────────────────────────────────┘

START
  │
  ├─ Input: {messages: [HumanMessage], session_id, ...}
  │
  ▼
┌──────────────────────────────┐
│   Node: retrieve_context     │
│                               │
│   1. Extract last user msg    │
│   2. Query long-term memory   │
│      - Vector similarity      │
│      - Filter by document     │
│      - Top 5 results          │
│   3. Format context           │
│   4. Update state.context     │
└──────────────────────────────┘
  │
  ├─ State: {messages, context: "relevant docs...", ...}
  │
  ▼
┌──────────────────────────────┐
│   Node: generate_response    │
│                               │
│   1. Build system prompt      │
│      - Include context        │
│   2. Get short-term memory    │
│   3. Combine:                 │
│      [SystemMsg, STM, Query]  │
│   4. Invoke LLM               │
│   5. Update short-term memory │
│   6. Return response          │
└──────────────────────────────┘
  │
  ├─ State: {messages: [..., AIMessage], ...}
  │
  ▼
END
  │
  └─ Output: {messages: [response]}
```

#### Key Methods

**upload_pdf()**:
```python
Process:
    1. Generate document_id
    2. pdf_processor.process_pdf() → chunks
    3. memory_manager.store_document_chunks()
    4. Return processing results

Benefits:
    - One-time processing
    - Persistent storage
    - Available across sessions
```

**query()**:
```python
Process:
    1. Prepare initial state
    2. Run LangGraph workflow
        a. Retrieve context (vector search)
        b. Generate response (LLM + context)
    3. Extract and return response

Features:
    - Context-aware
    - Memory-augmented
    - Session-persistent
```

**generate_summary()**:
```python
Process:
    1. Check if summary exists (cache)
    2. If not:
        a. Retrieve document chunks
        b. Build summary prompt
        c. Generate with LLM
        d. Store in long-term memory
    3. Return summary

Optimization:
    - Cache summaries
    - Avoid redundant generation
    - Reusable across sessions
```

### 4. Multi-Document Agent (`multi_document_agent.py`)

**Purpose**: Extend base agent with multi-document analysis capabilities.

**Inheritance**: `MultiDocumentResearchAgent(ResearchAssistantAgent)`

#### Advanced Features

**Cross-Reference Query**:
```python
cross_reference_query(question, document_ids)
    Process:
        1. For each document:
            - Retrieve relevant chunks (n=3)
        2. Group chunks by document
        3. Format context showing sources
        4. Generate synthesis prompt:
            - Common themes
            - Contradictions
            - Complementary info
        5. LLM generates cross-referenced answer
        6. Return with source attribution

    Output: {
        answer: str,
        sources: List[{doc, text, chunk}],
        documents_referenced: List[str]
    }
```

**Document Comparison**:
```python
compare_documents(document_ids, aspect)
    Process:
        1. Get summaries for all documents
        2. Build comparison prompt with aspect focus
        3. LLM analyzes:
            - Similarities
            - Differences
            - Unique contributions
            - Synthesis
        4. Store as insight
        5. Return comparison
```

**Comprehensive Report**:
```python
generate_comprehensive_report(topic, document_ids)
    Process:
        1. Cross-reference query for topic
        2. Find related info (top 10)
        3. Build structured report prompt:
            - Executive summary
            - Key findings
            - Detailed analysis
            - Conclusions
            - Sources
        4. Generate and store report
        5. Return report text
```

## Memory Design Deep Dive

### Short-term vs Long-term: Decision Matrix

| Aspect | Short-term Memory | Long-term Memory |
|--------|-------------------|------------------|
| **Purpose** | Conversation flow | Knowledge persistence |
| **Scope** | Current session | Across sessions |
| **Storage** | In-memory list | ChromaDB (disk) |
| **Size** | 20 messages | Unlimited (vector DB) |
| **Lifecycle** | Cleared on session end | Persists indefinitely |
| **Retrieval** | Direct access | Vector similarity search |
| **Use Cases** | Follow-up questions | Document content, summaries |
| **Speed** | Instant | Fast (indexed search) |
| **Cost** | Memory only | Storage + compute |

### Why Dual Memory?

**Short-term Benefits**:
- ✅ Fast conversation context
- ✅ No search overhead
- ✅ Maintains dialogue flow
- ✅ Handles "that", "this", "it" references

**Long-term Benefits**:
- ✅ Survives session restarts
- ✅ Scales to large documents
- ✅ Semantic search capabilities
- ✅ Cross-session learning

**Combined Power**:
```python
User: "Upload research_paper.pdf"
→ Stored in long-term

User: "What's the methodology?"
→ Retrieve from long-term + short-term context

User: "Can you elaborate on that?"
→ "that" resolved via short-term memory
→ Details retrieved from long-term memory
```

### ChromaDB Design Decisions

**Why ChromaDB?**
- ✅ Embedded database (no separate server)
- ✅ Automatic embedding generation
- ✅ Metadata filtering support
- ✅ Persistent storage
- ✅ Python-native

**Collection Schema**:
```python
Collection: "research_assistant_memory"
├─ Documents: Text chunks, summaries, insights
├─ Embeddings: Auto-generated vectors
├─ Metadata: {
│    document_id: str,
│    session_id: str,
│    type: "document_chunk" | "document_summary" | "conversation_insight",
│    chunk_index: int (optional),
│    total_chunks: int (optional),
│    [custom fields]
│  }
└─ IDs: Unique identifiers
```

**Query Strategy**:
```python
# Vector similarity search
results = collection.query(
    query_texts=[user_question],
    n_results=5,
    where={"document_id": "specific_doc"}  # Optional filter
)

# Returns:
{
    'documents': [[chunk1, chunk2, ...]],
    'metadatas': [[meta1, meta2, ...]],
    'distances': [[dist1, dist2, ...]]  # Lower = more similar
}
```

## LangGraph Integration

### Why LangGraph?

**Benefits**:
- ✅ Structured workflow definition
- ✅ State management
- ✅ Checkpointing support
- ✅ Node-based composition
- ✅ Built-in message handling

**Alternative Approaches Considered**:
- ❌ Direct LLM calls: No workflow structure
- ❌ LangChain chains: Less flexible for custom logic
- ✅ LangGraph: Best fit for agent workflows

### Graph Design

**Nodes**:
1. `retrieve_context`: Pure function, no side effects on external state
2. `generate_response`: Updates short-term memory as side effect

**Edges**:
- Linear flow (no conditionals needed for Q&A)
- Simple: START → retrieve → generate → END

**State Flow**:
```python
Initial State:
{
    messages: [HumanMessage("user query")],
    session_id: "session_001",
    current_document: None,
    context: "",
    last_query: ""
}

After retrieve_context:
{
    messages: [HumanMessage("user query")],
    session_id: "session_001",
    current_document: None,
    context: "Relevant chunks from ChromaDB...",
    last_query: "user query"
}

After generate_response:
{
    messages: [HumanMessage("user query"), AIMessage("response")],
    session_id: "session_001",
    current_document: None,
    context: "...",
    last_query: "user query"
}
```

### Checkpointing

**MemorySaver**:
- In-memory checkpoint storage
- Keyed by thread_id
- Enables conversation history within session
- Complements (not replaces) long-term memory

**Usage**:
```python
config = {"configurable": {"thread_id": session_id}}
graph.invoke(state, config)
# Subsequent calls with same thread_id maintain state
```

## Performance Optimizations

### 1. Token Efficiency
- **Chunking**: Respects token limits for embeddings
- **Overlap**: Balances context vs redundancy
- **Retrieval**: Only top-K results (not entire corpus)

### 2. Caching Strategy
- **Summaries**: Stored once, reused forever
- **Embeddings**: Generated once by ChromaDB
- **Short-term**: Avoids redundant LLM context

### 3. Search Optimization
- **Metadata Filtering**: Reduces search space
- **Vector Indexing**: Fast similarity search
- **Configurable K**: Balance quality vs speed

### 4. Memory Management
- **FIFO Eviction**: Short-term memory size-limited
- **Lazy Loading**: ChromaDB loads on-demand
- **Session Isolation**: Different sessions don't interfere

## Error Handling

### PDF Processing
```python
try:
    chunks = process_pdf(path)
except Exception as e:
    return {"success": False, "error": str(e)}
```

### Memory Retrieval
```python
try:
    results = collection.query(...)
    if not results or not results["documents"]:
        return []  # Graceful degradation
except Exception as e:
    print(f"Error: {e}")
    return []
```

### LLM Generation
- Temperature: 0.3 (balanced creativity/consistency)
- Retry logic: Implicit via Groq API
- Fallback: Clear error messages to user

## Security Considerations

### API Keys
- ⚠️ Currently hardcoded in `config.py`
- ✅ Should use environment variables
- ✅ Add to `.gitignore`

### File Access
- ✅ User controls PDF paths
- ⚠️ No path validation (should add)
- ✅ Read-only operations

### Data Privacy
- ✅ Local ChromaDB (no external storage)
- ✅ Session isolation
- ⚠️ No encryption at rest (ChromaDB limitation)

## Scalability

### Current Limits
- **Documents**: Unlimited (ChromaDB scales)
- **Chunks per document**: ~1000s (acceptable)
- **Concurrent sessions**: Limited by memory
- **Query speed**: O(log n) for vector search

### Scaling Strategies
1. **Horizontal**: Multiple ChromaDB instances
2. **Vertical**: GPU for embeddings
3. **Caching**: Redis for hot queries
4. **Async**: Parallel document processing

## Extension Points

### Adding New Document Types
```python
# Extend PDFProcessor
class DocxProcessor(PDFProcessor):
    def extract_text_from_docx(self, path):
        # Implementation
        pass
```

### Custom Embedding Models
```python
# In MemoryManager.__init__
from chromadb.utils import embedding_functions
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
self.collection = self.chroma_client.create_collection(
    embedding_function=embedding_fn
)
```

### Additional Tools
```python
# In LangGraph workflow
from langchain.tools import WikipediaQueryRun
tools = [WikipediaQueryRun()]
# Add tool node to graph
```

## Testing Strategy

### Unit Tests (Recommended)
```python
# test_pdf_processor.py
def test_chunk_text():
    processor = PDFProcessor(chunk_size=100)
    chunks = processor.chunk_text("text here")
    assert len(chunks) > 0
    assert all(c["token_count"] <= 100 for c in chunks)

# test_memory_manager.py
def test_short_term_memory_limit():
    mm = MemoryManager()
    for i in range(25):
        mm.add_to_short_term(HumanMessage(f"msg {i}"))
    assert len(mm.get_short_term_memory()) == 20
```

### Integration Tests
```python
# test_agent.py
def test_query_with_context():
    agent = ResearchAssistantAgent()
    agent.upload_pdf("test.pdf")
    response = agent.query("What is this about?")
    assert response != ""
    assert "test" in response.lower()
```

### End-to-End Tests
- See `example_usage.ipynb`
- Tests complete workflows
- Validates session persistence

## Lessons from Original Code

The reference implementation had critical issues fixed in this design:

### Issue 1: Memory Isolation
**Problem**: New `conversation_id` on each invoke
```python
# Original (WRONG)
response = graph.invoke({
    "conversation_id": str(uuid.uuid4())  # New ID every time!
})
```

**Solution**: Persistent session ID
```python
# Fixed
agent = ResearchAssistantAgent(session_id="persistent")
response = agent.query("question")  # Same ID throughout
```

### Issue 2: Graph Structure
**Problem**: Dead code path
```python
# Original
builder.add_conditional_edges("tool_calling_llm", tools_condition)
builder.add_edge("tool_calling_llm", END)  # Always taken!
```

**Solution**: Simplified graph
```python
# Fixed: No unnecessary conditionals
builder.add_edge("retrieve_context", "generate_response")
builder.add_edge("generate_response", END)
```

### Issue 3: Context Mixing
**Problem**: String context + message objects
```python
# Original
prompt = f"Context: {context}\n\nMessages: {state['messages']}"
llm.invoke(prompt)  # Type mismatch
```

**Solution**: Proper message formatting
```python
# Fixed
system_msg = SystemMessage(content=f"Context: {context}")
all_messages = [system_msg] + state["messages"]
llm.invoke(all_messages)
```

## Conclusion

This architecture provides:
- ✅ **Robust Memory**: Dual system with clear separation
- ✅ **Scalable Design**: ChromaDB handles growth
- ✅ **Clean Workflows**: LangGraph structure
- ✅ **Extensibility**: Modular components
- ✅ **Production-Ready**: Error handling, optimization

The design fixes critical bugs from the reference implementation while adding advanced features like multi-document analysis and comprehensive reporting.
