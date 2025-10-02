"""Configuration for Research Assistant Agent"""

# API Keys
GROQ_API_KEY = ""

# Model Configuration
LLM_MODEL = "llama-3.3-70b-versatile"

# ChromaDB Configuration
CHROMA_DB_PATH = "./chroma_research_db"
COLLECTION_NAME = "research_assistant_memory"

# PDF Processing Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Memory Configuration
MAX_SHORT_TERM_MESSAGES = 20
LONG_TERM_RETRIEVAL_COUNT = 5
