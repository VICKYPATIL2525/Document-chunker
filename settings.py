"""
Configuration file for the Text Chunking Tool.
"""

# Default chunking parameters
DEFAULT_CHUNKER_PARAMS = {
    "recursive_character": {
        "chunk_size": 700,
        "chunk_overlap": 70
    },
    "semantic": {
        "similarity_threshold": 0.75,
        "min_chunk_size": 3
    }
}

# Supported file types
SUPPORTED_INPUT_FORMATS = ['.txt', '.pdf', '.docx', '.doc']

# Supported output formats
SUPPORTED_OUTPUT_FORMATS = ['.csv', '.json', '.txt']

# Default output directory
DEFAULT_OUTPUT_DIR = 'output'

# Model configurations
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# UI Configuration
UI_CONFIG = {
    "page_title": "Text Chunking Tool",
    "page_icon": "📄",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# File size limits (in bytes)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# Chunk size limits
MIN_CHUNK_SIZE = 50
MAX_CHUNK_SIZE = 5000

# Similarity threshold limits
MIN_SIMILARITY_THRESHOLD = 0.1
MAX_SIMILARITY_THRESHOLD = 0.99
