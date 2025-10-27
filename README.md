# Text Chunking Tool

A modern, modular text chunking system with web interface and command-line tools.

## 🚀 Features

- **Multiple Chunking Strategies**: Recursive character splitting and semantic similarity-based chunking
- **File Format Support**: TXT, PDF, DOCX, DOC files
- **Output Formats**: CSV, JSON, TXT
- **Web Interface**: Modern Streamlit-based UI
- **Command Line Interface**: Batch processing capabilities
- **Modular Architecture**: Easy to extend and customize

## 📦 Installation

1. **Clone or download the project**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 Usage

### Web Interface

Run the Streamlit web application:

```bash
streamlit run app.py
```

Open your browser and navigate to `http://localhost:8501`

### Command Line Interface

Process a single document:

```bash
python cli.py document.pdf --chunker recursive_character --chunk-size 500
```

Process multiple documents in batch:

```bash
python cli.py *.pdf --chunker semantic --similarity-threshold 0.8 --batch
```

### Python API

```python
from src.processor import DocumentProcessor

# Initialize processor
processor = DocumentProcessor()

# Process a document
result = processor.process_document(
    "document.pdf",
    chunker_type="recursive_character",
    chunk_size=700,
    chunk_overlap=70
)

print(f"Created {result['total_chunks']} chunks")
```

## ⚙️ Configuration

### Chunking Methods

#### Recursive Character Chunking
- Splits text by characters with configurable overlap
- Parameters:
  - `chunk_size`: Maximum characters per chunk (default: 700)
  - `chunk_overlap`: Overlapping characters (default: 70)

#### Semantic Similarity Chunking
- Groups sentences by semantic similarity using AI embeddings
- Parameters:
  - `similarity_threshold`: Cosine similarity cutoff (default: 0.75)
  - `min_chunk_size`: Minimum sentences per chunk (default: 3)

### File Formats

**Input Formats:**
- `.txt` - Plain text files
- `.pdf` - PDF documents
- `.docx` - Microsoft Word documents
- `.doc` - Legacy Word documents

**Output Formats:**
- `.csv` - Comma-separated values
- `.json` - JSON format
- `.txt` - Plain text format

## 📁 Project Structure

```
new_chunker/
├── src/                    # Source code
│   ├── base.py            # Base classes and interfaces
│   ├── file_handlers.py  # File handling implementations
│   ├── chunkers.py       # Chunking strategy implementations
│   ├── output_handlers.py # Output format handlers
│   └── processor.py      # Main processing pipeline
├── config/               # Configuration files
│   └── settings.py       # Default settings
├── tests/               # Test files
├── docs/                # Documentation
├── app.py               # Streamlit web application
├── cli.py               # Command-line interface
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🔧 Architecture

The system follows a modular architecture with clear separation of concerns:

- **Base Classes**: Abstract interfaces for extensibility
- **File Handlers**: Handle different input file formats
- **Chunkers**: Implement different chunking strategies
- **Output Handlers**: Handle different output formats
- **Processor**: Orchestrates the entire pipeline

## 🧪 Testing

Run tests:

```bash
python -m pytest tests/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation in the `docs/` folder
- Review the examples in the code

## 🔄 Version History

- **v1.0.0**: Initial release with web interface and CLI
