"""
Streamlit web application for the Text Chunking Tool.
"""

import streamlit as st
import pandas as pd
import os
import tempfile
import base64
from datetime import datetime
from typing import Dict, Any, List

# Import our modular components
from src.processor import DocumentProcessor, BatchProcessor
from src.chunkers import ChunkerFactory
from src.file_handlers import FileHandlerFactory
from src.output_handlers import OutputHandlerFactory


# Page configuration
st.set_page_config(
    page_title="Text Chunking Tool",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .upload-section {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #c3e6cb;
    }
    .error-message {
        background-color: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #f5c6cb;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
    .info-box {
        background-color: #e7f3ff;
        border: 1px solid #b3d9ff;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processed_results' not in st.session_state:
    st.session_state.processed_results = None
if 'processing_method' not in st.session_state:
    st.session_state.processing_method = None
if 'file_info' not in st.session_state:
    st.session_state.file_info = None

# Initialize processor
@st.cache_resource
def get_processor():
    """Get cached document processor instance."""
    return DocumentProcessor()

processor = get_processor()

def create_download_link(df: pd.DataFrame, filename: str) -> str:
    """Create a download link for the DataFrame."""
    csv = df.to_csv(index=False, encoding='utf-8')
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">📥 Download CSV</a>'
    return href

def display_processing_results(results: Dict[str, Any]):
    """Display processing results in the UI."""
    st.success("✅ Document processed successfully!")
    
    # Display file information
    st.subheader("📄 File Information")
    file_info = results['file_info']
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Filename", file_info['filename'])
    with col2:
        st.metric("File Size", f"{file_info['file_size'] / 1024:.2f} KB")
    with col3:
        st.metric("File Type", file_info['file_type'].upper())
    
    # Display chunk information
    st.subheader("📊 Chunk Statistics")
    chunk_info = results['chunk_info']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Chunks", chunk_info['total_chunks'])
    with col2:
        st.metric("Avg Characters", f"{chunk_info['avg_length']:.0f}")
    with col3:
        st.metric("Min Characters", chunk_info['min_length'])
    with col4:
        st.metric("Max Characters", chunk_info['max_length'])
    
    # Display processing information
    st.subheader("⚙️ Processing Details")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Chunker Type:** {results['chunker_type']}")
        st.write(f"**Total Characters:** {results['total_characters']:,}")
    
    with col2:
        st.write(f"**Output File:** {os.path.basename(results['output_file'])}")
        st.write(f"**Chunker Parameters:** {results['chunker_params']}")

# Main UI
st.markdown('<h1 class="main-header">📄 Text Chunking Tool</h1>', unsafe_allow_html=True)

# Sidebar for configuration
st.sidebar.header("⚙️ Configuration")

# Processing method selection
available_chunkers = processor.get_available_chunkers()
chunker_display_names = {
    "recursive_character": "Recursive Character",
    "semantic": "Semantic Similarity"
}

processing_method = st.sidebar.selectbox(
    "Choose Processing Method",
    options=available_chunkers,
    format_func=lambda x: chunker_display_names.get(x, x.title()),
    help="Recursive Character: Splits text by characters with overlap\nSemantic Similarity: Groups sentences by semantic similarity"
)

# Method-specific parameters
st.sidebar.subheader("Parameters")
params = {}

if processing_method == "recursive_character":
    chunk_size = st.sidebar.slider("Chunk Size", 100, 2000, 700, 50)
    chunk_overlap = st.sidebar.slider("Chunk Overlap", 10, 200, 70, 10)
    params = {"chunk_size": chunk_size, "chunk_overlap": chunk_overlap}
    
elif processing_method == "semantic":
    similarity_threshold = st.sidebar.slider("Similarity Threshold", 0.5, 0.95, 0.75, 0.05)
    min_chunk_size = st.sidebar.slider("Minimum Chunk Size", 1, 10, 3, 1)
    params = {"similarity_threshold": similarity_threshold, "min_chunk_size": min_chunk_size}

# Output format selection
output_format = st.sidebar.selectbox(
    "Output Format",
    processor.get_supported_output_formats(),
    help="Choose the format for the output file"
)

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)
    st.subheader("📁 Upload Document")
    
    # Get supported file types
    supported_types = processor.get_supported_file_types()
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=[ext[1:] for ext in supported_types],  # Remove the dot
        help=f"Supported formats: {', '.join(supported_types)}"
    )
    
    if uploaded_file is not None:
        # Display file information
        file_details = {
            "Filename": uploaded_file.name,
            "File size": f"{uploaded_file.size / 1024:.2f} KB",
            "File type": uploaded_file.type
        }
        
        st.write("**File Information:**")
        for key, value in file_details.items():
            st.write(f"- {key}: {value}")
        
        # Process button
        if st.button("🚀 Process Document", type="primary"):
            with st.spinner("Processing document..."):
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_file_path = tmp_file.name
                
                try:
                    # Process the document
                    results = processor.process_document(
                        tmp_file_path, 
                        processing_method, 
                        output_format,
                        'output',
                        **params
                    )
                    
                    # Store in session state
                    st.session_state.processed_results = results
                    st.session_state.processing_method = processing_method
                    st.session_state.file_info = file_details
                    
                    # Display results
                    display_processing_results(results)
                    
                except Exception as e:
                    st.error(f"❌ Error processing document: {str(e)}")
                finally:
                    # Clean up temporary file
                    os.unlink(tmp_file_path)
    
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.subheader("📊 Quick Info")
    
    # Display supported formats
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    st.write("**Supported Input Formats:**")
    for fmt in processor.get_supported_file_types():
        st.write(f"• {fmt}")
    
    st.write("**Supported Output Formats:**")
    for fmt in processor.get_supported_output_formats():
        st.write(f"• {fmt}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Display current configuration
    if params:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.write("**Current Configuration:**")
        for key, value in params.items():
            st.write(f"• {key}: {value}")
        st.markdown('</div>', unsafe_allow_html=True)

# Results section
if st.session_state.processed_results is not None:
    st.markdown("---")
    st.subheader("📈 Detailed Analysis")
    
    results = st.session_state.processed_results
    
    # Load the output file for display
    try:
        if output_format == '.csv' and os.path.exists(results['output_file']):
            df = pd.read_csv(results['output_file'])
        else:
            # For other formats or if file doesn't exist, create a simple DataFrame
            # We need to get chunks from the processing results
            chunks = results.get('chunks', [])
            if not chunks:
                # If chunks aren't in results, we can't display them
                st.warning("Chunk data not available for display")
                st.stop()
            
            df = pd.DataFrame([
                {"chunk_id": i+1, "text": chunk, "character_count": len(chunk), "word_count": len(chunk.split())}
                for i, chunk in enumerate(chunks)
            ])
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📊 Statistics", "📝 Chunk Preview", "📋 Full Data"])
        
        with tab1:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.subheader("Character Distribution")
                st.bar_chart(df['character_count'])
            
            with col2:
                st.subheader("Word Distribution")
                st.bar_chart(df['word_count'])
            
            with col3:
                st.subheader("Summary Statistics")
                st.write(df[['character_count', 'word_count']].describe())
        
        with tab2:
            st.subheader("Chunk Content Preview")
            chunk_to_preview = st.selectbox("Select chunk to preview:", range(1, len(df) + 1))
            
            if chunk_to_preview:
                chunk_data = df[df['chunk_id'] == chunk_to_preview].iloc[0]
                st.write(f"**Chunk {chunk_to_preview}**")
                st.write(f"Characters: {chunk_data['character_count']} | Words: {chunk_data['word_count']}")
                st.text_area("Content:", chunk_data['text'], height=200)
        
        with tab3:
            st.subheader("Complete Dataset")
            st.dataframe(df, use_container_width=True)
            
            # Download button
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"chunks_{timestamp}.csv"
            
            st.markdown("### 📥 Download Results")
            st.markdown(create_download_link(df, filename), unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"Error loading results: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>🔧 Text Chunking Tool | Built with Streamlit</p>
        <p>Modular Architecture | Supports Multiple Formats</p>
    </div>
    """,
    unsafe_allow_html=True
)
