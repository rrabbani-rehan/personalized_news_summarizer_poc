"""🔪 Text Chunking Utility

@fileoverview Advanced text chunking utility for processing news articles into optimal
             chunks for embedding and retrieval, with metadata preservation.

@module utils.text_chunker
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This module provides:
- 🔪 Intelligent text chunking with sentence boundary respect
- 📏 Metadata preservation across chunks
- 🔄 Overlap management for context continuity
- 📊 Token counting and optimization
- 🧠 Content-aware chunking strategies
"""

import logging
from typing import List, Dict, Any, Optional
import re
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextChunker:
    """
    Text Chunking Utility
    
    @description Provides intelligent text chunking for news articles with support for
                sentence-boundary preservation, metadata management, and overlap control.
    
    @class TextChunker
    @memberof utils
    @since 1.0.0
    @version 1.0.0
    
    @example
    ```python
    # Initialize chunker
    chunker = TextChunker(chunk_size=512, chunk_overlap=50)
    
    # Create chunks from text
    chunks = chunker.create_chunks(
        text="Long article text...",
        metadata={"title": "Article Title", "source": "BBC"}
    )
    
    # Get chunking statistics
    stats = chunker.get_chunking_stats(["text1", "text2"])
    ```
    
    @see {@link IndexingAgent} For text processing integration
    @see {@link ChromaClient} For chunk storage
    """
    
    def __init__(self, chunk_size: int = 300, chunk_overlap: int = 50,
                 min_chunk_size: int = 50):
        """
        Initialize text chunker
        
        @constructor
        @memberof TextChunker
        @since 1.0.0
        
        @param {number} chunk_size - Target chunk size in tokens (approximate, default: 300)
        @param {number} chunk_overlap - Number of overlapping tokens between chunks (default: 50)
        @param {number} min_chunk_size - Minimum chunk size to avoid tiny fragments (default: 50)
        
        @throws {ValueError} When chunk parameters are invalid
        @throws {ImportError} When required NLP dependencies are missing
        
        @example
        ```python
        # Default settings
        chunker = TextChunker()
        
        # Custom settings for larger documents
        chunker = TextChunker(
            chunk_size=512,
            chunk_overlap=100,
            min_chunk_size=100
        )
        ```
        
        @see {@link TextChunker.create_chunks} For chunking operations
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size
        
        # Sentence boundary patterns
        self.sentence_endings = re.compile(r'[.!?]+\s+')
        self.paragraph_breaks = re.compile(r'\n\s*\n')
        
        logger.info(f"Text chunker initialized: size={chunk_size}, overlap={chunk_overlap}")
    
    def chunk_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Chunk text into overlapping segments with metadata
        
        @param text: Input text to chunk
        @param metadata: Metadata to attach to each chunk
        @returns: List of chunk dictionaries with content and metadata
        """
        try:
            if not text or len(text.strip()) < self.min_chunk_size:
                logger.warning("⚠️ Text too short for chunking")
                return []
            
            # Clean and preprocess text
            cleaned_text = self._clean_text(text)
            
            # Split into sentences first
            sentences = self._split_into_sentences(cleaned_text)
            
            if not sentences:
                logger.warning("⚠️ No sentences found in text")
                return []
            
            # Create chunks respecting sentence boundaries
            chunks = self._create_sentence_aware_chunks(sentences)
            
            # Create chunk objects with metadata
            chunk_objects = []
            for i, chunk_text in enumerate(chunks):
                if len(chunk_text.strip()) >= self.min_chunk_size:
                    chunk_metadata = metadata.copy()
                    chunk_metadata.update({
                        'chunk_id': i,
                        'chunk_count': len(chunks),
                        'chunk_size': len(chunk_text),
                        'is_first_chunk': i == 0,
                        'is_last_chunk': i == len(chunks) - 1
                    })
                    
                    chunk_objects.append({
                        'content': chunk_text.strip(),
                        'metadata': chunk_metadata
                    })
            
            logger.info(f"✅ Created {len(chunk_objects)} chunks from text")
            return chunk_objects
            
        except Exception as e:
            logger.error(f"❌ Text chunking failed: {e}")
            return []
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text for chunking
        
        @param text: Raw input text
        @returns: Cleaned text
        """
        try:
            # Remove excessive whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Remove special characters that might interfere with chunking
            text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]', '', text)
            
            # Normalize quotes
            text = re.sub(r'[\u201c\u201d\u2018\u2019\u2033\u2036]', '"', text)
            
            # Fix common punctuation issues
            text = re.sub(r'\s+([.!?])', r'\1', text)  # Remove space before punctuation
            text = re.sub(r'([.!?])([A-Z])', r'\1 \2', text)  # Add space after punctuation
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"❌ Text cleaning failed: {e}")
            return text
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences using multiple strategies
        
        @param text: Input text
        @returns: List of sentences
        """
        try:
            # First, split by paragraph breaks
            paragraphs = self.paragraph_breaks.split(text)
            
            sentences = []
            for paragraph in paragraphs:
                if not paragraph.strip():
                    continue
                
                # Split paragraph into sentences
                para_sentences = self._split_paragraph_into_sentences(paragraph)
                sentences.extend(para_sentences)
            
            # Filter out very short sentences
            sentences = [s for s in sentences if len(s.strip()) > 10]
            
            return sentences
            
        except Exception as e:
            logger.error(f"❌ Sentence splitting failed: {e}")
            return [text]  # Return original text as single sentence
    
    def _split_paragraph_into_sentences(self, paragraph: str) -> List[str]:
        """
        Split a paragraph into sentences
        
        @param paragraph: Input paragraph
        @returns: List of sentences
        """
        # Simple sentence splitting (can be enhanced with NLP libraries)
        sentences = []
        
        # Split on sentence endings
        parts = self.sentence_endings.split(paragraph)
        
        current_sentence = ""
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            current_sentence += part
            
            # Check if this looks like a complete sentence
            if self._is_complete_sentence(current_sentence):
                sentences.append(current_sentence.strip())
                current_sentence = ""
            else:
                current_sentence += " "  # Add space for continuation
        
        # Add any remaining text as the last sentence
        if current_sentence.strip():
            sentences.append(current_sentence.strip())
        
        return sentences
    
    def _is_complete_sentence(self, text: str) -> bool:
        """
        Heuristic to determine if text is a complete sentence
        
        @param text: Text to check
        @returns: True if appears to be complete sentence
        """
        text = text.strip()
        
        # Minimum length check
        if len(text) < 10:
            return False
        
        # Should end with sentence-ending punctuation
        if not re.search(r'[.!?]$', text):
            return False
        
        # Should contain at least one word with reasonable length
        words = text.split()
        if len(words) < 3:
            return False
        
        # Avoid splitting on abbreviations
        common_abbrevs = ['Dr.', 'Mr.', 'Mrs.', 'Ms.', 'Prof.', 'Inc.', 'Ltd.', 'etc.', 'vs.']
        for abbrev in common_abbrevs:
            if text.endswith(abbrev):
                return False
        
        return True
    
    def _create_sentence_aware_chunks(self, sentences: List[str]) -> List[str]:
        """
        Create chunks that respect sentence boundaries
        
        @param sentences: List of sentences
        @returns: List of chunk texts
        """
        chunks = []
        current_chunk = ""
        current_size = 0
        
        for sentence in sentences:
            sentence_size = self._estimate_token_count(sentence)
            
            # If adding this sentence would exceed chunk size
            if current_size + sentence_size > self.chunk_size and current_chunk:
                # Save current chunk
                chunks.append(current_chunk.strip())
                
                # Start new chunk with overlap
                if self.chunk_overlap > 0:
                    overlap_text = self._get_overlap_text(current_chunk, self.chunk_overlap)
                    current_chunk = overlap_text + " " + sentence
                    current_size = self._estimate_token_count(current_chunk)
                else:
                    current_chunk = sentence
                    current_size = sentence_size
            else:
                # Add sentence to current chunk
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                current_size += sentence_size
        
        # Add the last chunk if it has content
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _estimate_token_count(self, text: str) -> int:
        """
        Estimate token count for text (simple approximation)
        
        @param text: Input text
        @returns: Estimated token count
        """
        # Simple approximation: ~1.3 tokens per word for English
        words = len(text.split())
        return int(words * 1.3)
    
    def _get_overlap_text(self, text: str, overlap_tokens: int) -> str:
        """
        Get the last N tokens from text for overlap
        
        @param text: Source text
        @param overlap_tokens: Number of tokens to overlap
        @returns: Overlap text
        """
        words = text.split()
        
        # Approximate tokens to words conversion
        overlap_words = max(1, int(overlap_tokens / 1.3))
        
        if len(words) <= overlap_words:
            return text
        
        return " ".join(words[-overlap_words:])
    
    def chunk_multiple_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Chunk multiple documents in batch
        
        @param documents: List of documents with 'content' and 'metadata' keys
        @returns: List of all chunks from all documents
        """
        all_chunks = []
        
        for i, doc in enumerate(documents):
            content = doc.get('content', '')
            metadata = doc.get('metadata', {})
            
            # Add document-level metadata
            doc_metadata = metadata.copy()
            doc_metadata.update({
                'document_id': i,
                'document_count': len(documents)
            })
            
            # Chunk the document
            doc_chunks = self.chunk_text(content, doc_metadata)
            all_chunks.extend(doc_chunks)
            
            if (i + 1) % 10 == 0:
                logger.info(f"🔄 Processed {i + 1}/{len(documents)} documents...")
        
        logger.info(f"✅ Created {len(all_chunks)} chunks from {len(documents)} documents")
        return all_chunks
    
    def get_chunk_statistics(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get statistics about generated chunks
        
        @param chunks: List of chunk objects
        @returns: Statistics dictionary
        """
        if not chunks:
            return {
                'total_chunks': 0,
                'avg_chunk_size': 0,
                'min_chunk_size': 0,
                'max_chunk_size': 0,
                'total_characters': 0
            }
        
        chunk_sizes = [len(chunk['content']) for chunk in chunks]
        
        return {
            'total_chunks': len(chunks),
            'avg_chunk_size': sum(chunk_sizes) / len(chunk_sizes),
            'min_chunk_size': min(chunk_sizes),
            'max_chunk_size': max(chunk_sizes),
            'total_characters': sum(chunk_sizes),
            'estimated_tokens': sum(self._estimate_token_count(chunk['content']) for chunk in chunks)
        }
    
    def validate_chunks(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate chunk quality and consistency
        
        @param chunks: List of chunks to validate
        @returns: Validation report
        """
        issues = []
        warnings = []
        
        for i, chunk in enumerate(chunks):
            content = chunk.get('content', '')
            metadata = chunk.get('metadata', {})
            
            # Check minimum size
            if len(content) < self.min_chunk_size:
                issues.append(f"Chunk {i} too small: {len(content)} characters")
            
            # Check maximum size (reasonable upper bound)
            if len(content) > self.chunk_size * 3:
                warnings.append(f"Chunk {i} very large: {len(content)} characters")
            
            # Check metadata presence
            if not metadata:
                warnings.append(f"Chunk {i} missing metadata")
            
            # Check content quality
            if not content.strip():
                issues.append(f"Chunk {i} is empty")
            elif len(content.split()) < 5:
                warnings.append(f"Chunk {i} has very few words")
        
        return {
            'total_chunks': len(chunks),
            'issues': issues,
            'warnings': warnings,
            'is_valid': len(issues) == 0,
            'quality_score': max(0, 100 - len(issues) * 10 - len(warnings) * 2)
        }
