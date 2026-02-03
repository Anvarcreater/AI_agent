"""
Document processing for RAG pipeline.
"""
import os
import json
import pandas as pd
from typing import List, Dict
from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument
import markdown


class DocumentProcessor:
    """Process documents for RAG ingestion."""
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extract text from various file formats.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text content
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return DocumentProcessor._extract_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return DocumentProcessor._extract_docx(file_path)
        elif file_ext == '.txt':
            return DocumentProcessor._extract_txt(file_path)
        elif file_ext == '.md':
            return DocumentProcessor._extract_markdown(file_path)
        elif file_ext == '.xlsx':
            return DocumentProcessor._extract_excel(file_path)
        elif file_ext == '.csv':
            return DocumentProcessor._extract_csv(file_path)
        elif file_ext == '.json':
            return DocumentProcessor._extract_json(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    @staticmethod
    def _extract_pdf(file_path: str) -> str:
        """Extract text from PDF."""
        text = []
        with open(file_path, 'rb') as file:
            pdf_reader = PdfReader(file)
            for page in pdf_reader.pages:
                text.append(page.extract_text())
        return '\n'.join(text)
    
    @staticmethod
    def _extract_docx(file_path: str) -> str:
        """Extract text from DOCX."""
        doc = DocxDocument(file_path)
        return '\n'.join([paragraph.text for paragraph in doc.paragraphs])
    
    @staticmethod
    def _extract_txt(file_path: str) -> str:
        """Extract text from TXT."""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    @staticmethod
    def _extract_markdown(file_path: str) -> str:
        """Extract text from Markdown."""
        with open(file_path, 'r', encoding='utf-8') as file:
            md_content = file.read()
            # Convert to plain text (strip markdown formatting)
            return markdown.markdown(md_content)
            
    @staticmethod
    def _extract_excel(file_path: str) -> str:
        """Extract text from Excel."""
        df = pd.read_excel(file_path)
        return df.to_string(index=False)
        
    @staticmethod
    def _extract_csv(file_path: str) -> str:
        """Extract text from CSV."""
        df = pd.read_csv(file_path)
        return df.to_string(index=False)
        
    @staticmethod
    def _extract_json(file_path: str) -> str:
        """Extract text from JSON."""
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            return json.dumps(data, indent=2)
    
    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> List[Dict[str, any]]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk in characters
            chunk_overlap: Overlap between chunks
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            chunks.append({
                "text": chunk_text,
                "start_char": start,
                "end_char": end,
                "chunk_index": len(chunks)
            })
            
            start += chunk_size - chunk_overlap
        
        return chunks
    
    @staticmethod
    def semantic_chunk(text: str, max_chunk_size: int = 1000) -> List[Dict[str, any]]:
        """
        Split text by paragraphs/sections for better semantic coherence.
        
        Args:
            text: Text to chunk
            max_chunk_size: Maximum size of each chunk
            
        Returns:
            List of chunk dictionaries
        """
        # Split by double newlines (paragraphs)
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        chunk_index = 0
        
        for para in paragraphs:
            if len(current_chunk) + len(para) <= max_chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "chunk_index": chunk_index
                    })
                    chunk_index += 1
                current_chunk = para + "\n\n"
        
        # Add remaining chunk
        if current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "chunk_index": chunk_index
            })
        
        return chunks
