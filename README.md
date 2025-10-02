![Research Assistant Web UI](research_agent.png)
# Research Assistant AI Agent with Memory
A sophisticated AI research assistant built with LangGraph that can read PDF documents and answer queries intelligently, leveraging both short-term and long-term memory systems.

## 🎯 Features

### Core Capabilities
- **📄 PDF Processing**: Extract and intelligently chunk PDF documents
- **🧠 Dual Memory System**:
  - **Short-term Memory**: Maintains conversation context within current session
  - **Long-term Memory**: Persistent knowledge storage across sessions using ChromaDB
- **🔍 Intelligent Query Handling**: Natural language queries with context-aware responses
- **📊 Document Summarization**: Auto-generate and store document summaries
- **🔗 Multi-document Support**: Cross-reference and compare multiple documents
- **📈 Memory Visualization**: Track and visualize memory usage

### Advanced Features
- **Cross-document Analysis**: Find patterns and connections across multiple PDFs
- **Comparative Analysis**: Compare documents on specific aspects
- **Comprehensive Reports**: Generate detailed reports synthesizing multiple sources
- **Session Persistence**: Resume previous sessions with full context retention

## 📸 Web Application Interface

The Research Assistant includes a modern, intuitive web interface for seamless interaction:

**Key Interface Features**:
- **Left Panel**: Document management with upload progress and list view
- **Center Panel**: Interactive chat interface with AI responses
- **Right Panel**: Real-time memory statistics and session information
- **Drag & Drop Upload**: Easy PDF document uploading
- **Source Citations**: See which document chunks informed each answer
- **Responsive Design**: Works on desktop and tablet devices

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                   Research Assistant Agent                   │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │              │    │              │    │              │  │
│  │ PDF Processor│───▶│ Memory Mgr   │───▶│  LangGraph   │  │
│  │              │    │              │    │   Agent      │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │          │
│         │                    │                    │          │
│         ▼                    ▼                    ▼          │
│  Text Extraction      ┌─────────────┐      State Graph      │
│  Chunking             │  ChromaDB   │      Workflow         │
│  Token Counting       │ (Long-term) │      Checkpointing    │
│                       └─────────────┘                        │
│                                                               │
│                       ┌─────────────┐                        │
│                       │   Groq LLM  │                        │
│                       │  (Llama 3)  │                        │
│                       └─────────────┘                        │
└─────────────────────────────────────────────────────────────┘
```

### Memory Design

#### Short-term Memory (Session-based)
- **Purpose**: Maintain conversation context within current session
- **Implementation**: In-memory list of messages with size limit (max 20 messages)
- **Lifecycle**: Cleared when session ends
- **Use Case**: Follow-up questions, contextual queries, conversation flow

#### Long-term Memory (Persistent)
- **Purpose**: Store document content and insights across sessions
- **Implementation**: ChromaDB vector database with semantic search
- **Lifecycle**: Persists indefinitely until explicitly deleted
- **Storage Types**:
  - Document chunks (from PDFs)
  - Document summaries
  - Conversation insights
- **Retrieval**: Vector similarity search for relevant context

### LangGraph Workflow

```
START
  │
  ▼
┌─────────────────────┐
│ Retrieve Context    │ ← Query long-term memory
│ (Vector Search)     │
└─────────────────────┘
  │
  ▼
┌─────────────────────┐
│ Generate Response   │ ← LLM with context + short-term memory
│ (LLM + Memory)      │
└─────────────────────┘
  │
  ▼
END
```

## 📦 Installation

### Requirements
- Python 3.10+
- Groq API key

### Setup

1. **Clone or download the project**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure API key** in `config.py`:
```python
GROQ_API_KEY = "your_groq_api_key_here"
```

## 🚀 Usage

### Basic Usage

```python
from research_agent import ResearchAssistantAgent

# Initialize agent
agent = ResearchAssistantAgent(session_id="my_session_001")

# Upload PDF
result = agent.upload_pdf(
    pdf_path="path/to/document.pdf",
    document_name="Research Paper"
)

# Query the document
response = agent.query("What is the main finding of this paper?")
print(response)

# Generate summary
summary = agent.generate_summary("Research Paper")
print(summary)
```

### Multi-document Analysis

```python
from multi_document_agent import MultiDocumentResearchAgent

# Initialize multi-doc agent
multi_agent = MultiDocumentResearchAgent(session_id="multi_session_001")

# Upload multiple PDFs
multi_agent.upload_pdf("paper1.pdf", "ML Research")
multi_agent.upload_pdf("paper2.pdf", "DL Study")

# Cross-reference query
result = multi_agent.cross_reference_query(
    question="Compare the methodologies used",
    document_ids=["ML Research", "DL Study"]
)

print(result['answer'])
print(f"Sources: {result['documents_referenced']}")

# Compare documents
comparison = multi_agent.compare_documents(
    document_ids=["ML Research", "DL Study"],
    aspect="methodology"
)
print(comparison)

# Generate comprehensive report
report = multi_agent.generate_comprehensive_report(
    topic="Machine Learning Approaches"
)
print(report)
```

### Session Persistence (Long-term Memory Demo)

```python
# Session 1: Upload and query
agent1 = ResearchAssistantAgent(session_id="persistent_session")
agent1.upload_pdf("document.pdf", "My Document")
agent1.query("What is this about?")
agent1.clear_session()  # Clear short-term memory

# Session 2: Same session_id, documents still available!
agent2 = ResearchAssistantAgent(session_id="persistent_session")
response = agent2.query("Summarize the document we discussed")
# ✓ Works! Long-term memory persists across sessions
```

## 📊 Example Queries

### Single Document Queries
```python
# General questions
agent.query("What is the main topic of this document?")

# Specific information
agent.query("What methodology was used in the experiment?")

# Follow-up (uses short-term memory)
agent.query("Can you explain that in more detail?")

# Document-specific
agent.query("What were the conclusions?", document_id="Research Paper")
```

### Multi-document Queries
```python
# Cross-reference
multi_agent.cross_reference_query(
    "How do these papers define neural networks?"
)

# Find related info across all docs
multi_agent.find_related_information("deep learning", top_k=5)

# Compare on specific aspect
multi_agent.compare_documents(
    document_ids=["Paper1", "Paper2"],
    aspect="results"
)
```

## 🧪 Testing and Evaluation

See `example_usage.ipynb` for comprehensive test scenarios demonstrating:

1. ✅ PDF upload and processing
2. ✅ Short-term memory (conversation context)
3. ✅ Long-term memory (session persistence)
4. ✅ Document summarization
5. ✅ Multi-document cross-referencing
6. ✅ Document comparison
7. ✅ Memory statistics and visualization

## 📁 Project Structure

```
.
├── config.py                    # Configuration and API keys
├── pdf_processor.py             # PDF extraction and chunking
├── memory_manager.py            # Dual memory system
├── research_agent.py            # Core LangGraph agent
├── multi_document_agent.py      # Multi-doc capabilities
├── example_usage.ipynb          # Usage examples and tests
├── requirements.txt             # Dependencies
└── README.md                    # This file
```

## 🔧 Configuration

Edit `config.py` to customize:

```python
# Model Configuration
LLM_MODEL = "llama-3.3-70b-versatile"  # Groq model

# ChromaDB Configuration
CHROMA_DB_PATH = "./chroma_research_db"  # Storage path
COLLECTION_NAME = "research_assistant_memory"

# PDF Processing
CHUNK_SIZE = 1000          # Tokens per chunk
CHUNK_OVERLAP = 200        # Overlap between chunks

# Memory Configuration
MAX_SHORT_TERM_MESSAGES = 20         # Max conversation messages
LONG_TERM_RETRIEVAL_COUNT = 5        # Results per query
```

## 🎨 Memory Visualization

```python
# Get memory statistics
stats = agent.get_memory_stats()
print(stats)
# {
#   'session_id': 'session_001',
#   'short_term_messages': 8,
#   'long_term_items': 156,
#   'documents_stored': 2
# }

# Document statistics
doc_stats = multi_agent.get_document_statistics()
print(doc_stats)
# {
#   'total_documents': 2,
#   'documents': [
#     {'document_id': 'ML Research', 'chunk_count': 78, 'has_summary': True},
#     {'document_id': 'DL Study', 'chunk_count': 82, 'has_summary': True}
#   ]
# }
```

## 🎯 Key Implementation Details

### PDF Processing Pipeline
1. **Text Extraction**: Uses PyPDF to extract text from PDF
2. **Intelligent Chunking**: Sentence-based chunking with token counting
3. **Overlap Strategy**: Maintains context across chunks
4. **Metadata Attachment**: Tracks source, chunk index, document name

### Memory Storage Strategy

**Document Chunks**:
- ID format: `{document_id}_chunk_{index}`
- Metadata: `document_id`, `session_id`, `chunk_index`, `source`, `type`

**Summaries**:
- ID format: `{document_id}_summary`
- Cached to avoid regeneration
- Updateable if document changes

**Insights**:
- ID format: `insight_{session_id}_{uuid}`
- Stores important conversation insights
- Metadata: `session_id`, `type`, custom fields

### Vector Search
- **Embedding**: ChromaDB default embedding function
- **Similarity**: Cosine similarity for semantic search
- **Filtering**: Metadata-based filtering (by document, type, session)
- **Ranking**: Distance-based relevance scoring

## 🚧 Bonus Features Implemented

✅ **Document Summarization**: Auto-generate and cache summaries
✅ **Multi-document Support**: Cross-referencing and comparison
✅ **Memory Visualization**: Stats tracking and reporting
✅ **Comprehensive Reports**: Synthesize information from multiple sources
✅ **Session Persistence**: Resume sessions with full context

## 🔍 Technical Highlights

### Addressing Original Code Issues
The reference implementation (`ai_agent_long_term_memory.ipynb`) had critical bugs:
1. ❌ **Memory Isolation Bug**: New UUID per invoke → amnesia
2. ❌ **Graph Structure Issue**: Tools never executed

This implementation **fixes these issues**:
1. ✅ **Persistent Session ID**: Consistent across invokes
2. ✅ **Proper Memory Retrieval**: Vector search with filtering
3. ✅ **Clean Graph Architecture**: Linear workflow optimized for Q&A
4. ✅ **Dual Memory System**: Clear separation of short/long-term

### Performance Optimizations
- Token counting for efficient chunking
- Sentence-based splitting for natural boundaries
- Metadata filtering to reduce search space
- Summary caching to avoid regeneration
- Configurable retrieval limits

## 📝 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Feel free to extend this project with:
- Additional document formats (DOCX, TXT, HTML)
- More embedding models
- Advanced retrieval strategies (hybrid search, re-ranking)
- UI/web interface
- Streaming responses
- Multi-language support

## 📞 Support

For issues or questions, refer to:
- `example_usage.ipynb` for usage examples
- Code comments for implementation details
- This README for architecture overview
