"""
Command-line interface for the Text Chunking Tool.
"""

import argparse
import os
import sys
from typing import List, Dict, Any

from src.processor import DocumentProcessor, BatchProcessor


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Text Chunking Tool - Process documents into chunks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py document.pdf --chunker recursive_character --chunk-size 500
  python cli.py *.pdf --chunker semantic --similarity-threshold 0.8 --batch
  python cli.py document.docx --output-format json --output-dir results
        """
    )
    
    # Input arguments
    parser.add_argument(
        "files",
        nargs="+",
        help="Input file(s) to process"
    )
    
    # Chunker selection
    parser.add_argument(
        "--chunker",
        choices=["recursive_character", "semantic"],
        default="recursive_character",
        help="Chunking method to use (default: recursive_character)"
    )
    
    # Recursive character parameters
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=700,
        help="Chunk size for recursive character chunker (default: 700)"
    )
    
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=70,
        help="Chunk overlap for recursive character chunker (default: 70)"
    )
    
    # Semantic parameters
    parser.add_argument(
        "--similarity-threshold",
        type=float,
        default=0.75,
        help="Similarity threshold for semantic chunker (default: 0.75)"
    )
    
    parser.add_argument(
        "--min-chunk-size",
        type=int,
        default=3,
        help="Minimum chunk size for semantic chunker (default: 3)"
    )
    
    # Output arguments
    parser.add_argument(
        "--output-format",
        choices=[".csv", ".json", ".txt"],
        default=".csv",
        help="Output format (default: .csv)"
    )
    
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Output directory (default: output)"
    )
    
    # Processing options
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Process multiple files in batch mode"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    # Validate files
    valid_files = []
    for file_path in args.files:
        if os.path.exists(file_path):
            valid_files.append(file_path)
        else:
            print(f"Warning: File not found: {file_path}")
    
    if not valid_files:
        print("Error: No valid files found")
        sys.exit(1)
    
    # Prepare chunker parameters
    chunker_params = {}
    if args.chunker == "recursive_character":
        chunker_params = {
            "chunk_size": args.chunk_size,
            "chunk_overlap": args.chunk_overlap
        }
    elif args.chunker == "semantic":
        chunker_params = {
            "similarity_threshold": args.similarity_threshold,
            "min_chunk_size": args.min_chunk_size
        }
    
    # Initialize processor
    processor = DocumentProcessor()
    
    try:
        if args.batch and len(valid_files) > 1:
            # Batch processing
            batch_processor = BatchProcessor(processor)
            results = batch_processor.process_batch(
                valid_files,
                args.chunker,
                args.output_format,
                args.output_dir,
                **chunker_params
            )
            
            # Display batch results
            successful = sum(1 for r in results if r.get("success", False))
            failed = len(results) - successful
            
            print(f"\nBatch processing completed:")
            print(f"  Successful: {successful}")
            print(f"  Failed: {failed}")
            
            if args.verbose:
                for result in results:
                    if result.get("success", False):
                        print(f"  ✓ {result['input_file']} -> {result['output_file']}")
                    else:
                        print(f"  ✗ {result['input_file']}: {result.get('error', 'Unknown error')}")
        
        else:
            # Single file processing
            for file_path in valid_files:
                print(f"Processing: {file_path}")
                
                result = processor.process_document(
                    file_path,
                    args.chunker,
                    args.output_format,
                    args.output_dir,
                    **chunker_params
                )
                
                if result["success"]:
                    print(f"  ✓ Success: {result['output_file']}")
                    print(f"  ✓ Chunks: {result['total_chunks']}")
                    print(f"  ✓ Characters: {result['total_characters']:,}")
                    
                    if args.verbose:
                        chunk_info = result['chunk_info']
                        print(f"  ✓ Avg chunk length: {chunk_info['avg_length']:.0f}")
                        print(f"  ✓ Min/Max length: {chunk_info['min_length']}/{chunk_info['max_length']}")
                else:
                    print(f"  ✗ Failed: {result.get('error', 'Unknown error')}")
    
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
