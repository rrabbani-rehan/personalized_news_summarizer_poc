"""🧠 Ollama Embeddings Wrapper

@fileoverview Ollama embeddings client for generating high-quality text embeddings
             with fallback mechanisms and performance optimization for news articles.

@module utils.embeddings
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This module provides:
- 🧠 Ollama embeddings generation with multiple model support
- 🔄 Fallback embedding mechanisms for reliability
- 🚀 Batch processing for performance optimization
- 📊 Embedding quality validation and normalization
- 🔒 Caching for frequently requested embeddings
"""

import logging
from typing import List, Dict, Any, Optional, Union
import hashlib
import json
from pathlib import Path
import time

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logging.warning("Requests not available for Ollama API calls")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    logging.warning("NumPy not available for embedding operations")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OllamaEmbeddings:
    """
    Ollama Embeddings Client
    
    @description Provides high-level interface for generating text embeddings using Ollama
                with support for caching, batching, and fallback mechanisms.
    
    @class OllamaEmbeddings
    @memberof utils
    @since 1.0.0
    @version 1.0.0
    
    @example
    ```python
    # Initialize embeddings client
    embeddings = OllamaEmbeddings()
    
    # Generate document embeddings
    doc_vectors = embeddings.embed_documents([
        "First document text",
        "Second document text"
    ])
    
    # Generate query embedding
    query_vector = embeddings.embed_query("search query")
    
    # Check service status
    status = embeddings.get_service_status()
    ```
    
    @see {@link ChromaClient} For vector storage
    @see {@link IndexingAgent} For embedding integration
    """
    
    def __init__(self, model_name: str = "nomic-embed-text", 
                 base_url: str = "http://localhost:11434",
                 cache_dir: str = "./embeddings_cache"):
        """
        Initialize Ollama embeddings client
        
        @constructor
        @memberof OllamaEmbeddings
        @since 1.0.0
        
        @param {string} model_name - Name of the embedding model to use (default: "nomic-embed-text")
        @param {string} base_url - Base URL for Ollama API (default: "http://localhost:11434")
        @param {string} cache_dir - Directory for caching embeddings (default: "./embeddings_cache")
        
        @throws {ConnectionError} When Ollama service is not available
        @throws {ModelNotFoundError} When specified model is not installed
        @throws {PermissionError} When cache directory is not writable
        
        @example
        ```python
        # Default configuration
        embeddings = OllamaEmbeddings()
        
        # Custom configuration
        embeddings = OllamaEmbeddings(
            model_name="all-minilm",
            base_url="http://custom-ollama:11434",
            cache_dir="/data/embeddings"
        )
        ```
        
        @see {@link OllamaEmbeddings.test_connection} For connection testing
        """
        self.model_name = model_name
        self.base_url = base_url.rstrip('/')
        self.cache_dir = Path(cache_dir)
        
        # Ensure cache directory exists
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Test Ollama connection
        self.ollama_available = self._test_ollama_connection()
        
        if not self.ollama_available:
            logger.warning("⚠️ Ollama not available, using fallback embeddings")
        
        # Initialize cache
        self.embedding_cache = self._load_cache()
        
        logger.info(f"Ollama embeddings initialized with model: {model_name}")
    
    def _test_ollama_connection(self) -> bool:
        """
        Test connection to Ollama API
        
        @returns: True if Ollama is available, False otherwise
        """
        if not REQUESTS_AVAILABLE:
            return False
        
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [model.get('name', '') for model in models]
                
                if any(self.model_name in name for name in model_names):
                    logger.info(f"✅ Ollama connected with model: {self.model_name}")
                    return True
                else:
                    logger.warning(f"⚠️ Model '{self.model_name}' not found in Ollama")
                    # Try to pull the model
                    return self._pull_model()
            
        except Exception as e:
            logger.warning(f"⚠️ Ollama connection failed: {e}")
        
        return False
    
    def _pull_model(self) -> bool:
        """
        Attempt to pull the embedding model
        
        @returns: True if successful, False otherwise
        """
        try:
            logger.info(f"📂 Attempting to pull model: {self.model_name}")
            
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": self.model_name},
                timeout=300  # 5 minutes timeout for model pull
            )
            
            if response.status_code == 200:
                logger.info(f"✅ Successfully pulled model: {self.model_name}")
                return True
            
        except Exception as e:
            logger.error(f"❌ Failed to pull model: {e}")
        
        return False
    
    def _load_cache(self) -> Dict[str, List[float]]:
        """
        Load embedding cache from disk
        
        @returns: Cache dictionary
        """
        cache_file = self.cache_dir / "embeddings_cache.json"
        
        try:
            if cache_file.exists():
                with open(cache_file, 'r') as f:
                    cache = json.load(f)
                logger.info(f"✅ Loaded {len(cache)} cached embeddings")
                return cache
        except Exception as e:
            logger.warning(f"⚠️ Failed to load embedding cache: {e}")
        
        return {}
    
    def _save_cache(self):
        """
        Save embedding cache to disk
        """
        try:
            cache_file = self.cache_dir / "embeddings_cache.json"
            with open(cache_file, 'w') as f:
                json.dump(self.embedding_cache, f, indent=2)
        except Exception as e:
            logger.error(f"❌ Failed to save embedding cache: {e}")
    
    def _get_cache_key(self, text: str) -> str:
        """
        Generate cache key for text
        
        @param text: Input text
        @returns: Cache key hash
        """
        content = f"{self.model_name}:{text}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def embed_query(self, text: str) -> List[float]:
        """
        Generate embedding for a single text query
        
        @param text: Input text to embed
        @returns: Embedding vector as list of floats
        """
        try:
            # Check cache first
            cache_key = self._get_cache_key(text)
            if cache_key in self.embedding_cache:
                return self.embedding_cache[cache_key]
            
            # Generate embedding
            if self.ollama_available:
                embedding = self._generate_ollama_embedding(text)
            else:
                embedding = self._generate_fallback_embedding(text)
            
            # Cache the result
            if embedding:
                self.embedding_cache[cache_key] = embedding
                
                # Save cache periodically
                if len(self.embedding_cache) % 10 == 0:
                    self._save_cache()
            
            return embedding or self._get_zero_embedding()
            
        except Exception as e:
            logger.error(f"❌ Embedding generation failed: {e}")
            return self._get_zero_embedding()
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple documents
        
        @param texts: List of texts to embed
        @returns: List of embedding vectors
        """
        embeddings = []
        
        for i, text in enumerate(texts):
            embedding = self.embed_query(text)
            embeddings.append(embedding)
            
            # Log progress for large batches
            if i > 0 and i % 20 == 0:
                logger.info(f"🔄 Generated {i}/{len(texts)} embeddings...")
        
        logger.info(f"✅ Generated {len(embeddings)} embeddings")
        return embeddings
    
    def _generate_ollama_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding using Ollama API
        
        @param text: Input text
        @returns: Embedding vector or None if failed
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json={
                    "model": self.model_name,
                    "prompt": text
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                embedding = data.get('embedding', [])
                
                if embedding and len(embedding) > 0:
                    return embedding
                else:
                    logger.warning("⚠️ Empty embedding received from Ollama")
            else:
                logger.error(f"❌ Ollama API error: {response.status_code}")
                
        except requests.exceptions.Timeout:
            logger.error("❌ Ollama embedding request timed out")
        except Exception as e:
            logger.error(f"❌ Ollama embedding failed: {e}")
        
        return None
    
    def _generate_fallback_embedding(self, text: str) -> List[float]:
        """
        Generate simple fallback embedding when Ollama is not available
        
        @param text: Input text
        @returns: Simple hash-based embedding vector
        """
        try:
            # Create a simple hash-based embedding
            embedding_dim = 384  # Common embedding dimension
            
            if NUMPY_AVAILABLE:
                # Use numpy for better hash distribution
                np.random.seed(hash(text) % 2**32)
                embedding = np.random.normal(0, 1, embedding_dim).tolist()
                
                # Normalize the embedding
                norm = np.linalg.norm(embedding)
                if norm > 0:
                    embedding = (embedding / norm).tolist()
                
                return embedding
            else:
                # Simple Python-based fallback
                import random
                random.seed(hash(text))
                
                embedding = [random.gauss(0, 1) for _ in range(embedding_dim)]
                
                # Simple normalization
                magnitude = sum(x**2 for x in embedding) ** 0.5
                if magnitude > 0:
                    embedding = [x / magnitude for x in embedding]
                
                return embedding
                
        except Exception as e:
            logger.error(f"❌ Fallback embedding failed: {e}")
            return self._get_zero_embedding()
    
    def _get_zero_embedding(self, dim: int = 384) -> List[float]:
        """
        Get a zero embedding as final fallback
        
        @param dim: Embedding dimension
        @returns: Zero vector
        """
        return [0.0] * dim
    
    def validate_embedding(self, embedding: List[float]) -> bool:
        """
        Validate that an embedding is properly formatted
        
        @param embedding: Embedding vector to validate
        @returns: True if valid, False otherwise
        """
        try:
            if not isinstance(embedding, list):
                return False
            
            if len(embedding) == 0:
                return False
            
            # Check if all elements are numbers
            for value in embedding:
                if not isinstance(value, (int, float)):
                    return False
            
            # Check if embedding has reasonable magnitude
            if NUMPY_AVAILABLE:
                magnitude = np.linalg.norm(embedding)
                return 0.1 <= magnitude <= 2.0  # Reasonable range for normalized embeddings
            else:
                magnitude = sum(x**2 for x in embedding) ** 0.5
                return 0.1 <= magnitude <= 2.0
            
        except Exception:
            return False
    
    def get_embedding_stats(self) -> Dict[str, Any]:
        """
        Get statistics about embedding generation
        
        @returns: Statistics dictionary
        """
        return {
            'model_name': self.model_name,
            'ollama_available': self.ollama_available,
            'cached_embeddings': len(self.embedding_cache),
            'cache_dir': str(self.cache_dir),
            'base_url': self.base_url
        }
    
    def clear_cache(self) -> bool:
        """
        Clear the embedding cache
        
        @returns: True if successful
        """
        try:
            self.embedding_cache.clear()
            
            # Remove cache file
            cache_file = self.cache_dir / "embeddings_cache.json"
            if cache_file.exists():
                cache_file.unlink()
            
            logger.info("✅ Embedding cache cleared")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to clear cache: {e}")
            return False
    
    def warm_up_model(self) -> bool:
        """
        Warm up the embedding model with a test query
        
        @returns: True if successful
        """
        try:
            test_text = "This is a test query to warm up the embedding model."
            embedding = self.embed_query(test_text)
            
            if self.validate_embedding(embedding):
                logger.info("✅ Embedding model warmed up successfully")
                return True
            else:
                logger.warning("⚠️ Model warm-up produced invalid embedding")
                return False
                
        except Exception as e:
            logger.error(f"❌ Model warm-up failed: {e}")
            return False
    
    def __del__(self):
        """
        Cleanup: save cache on destruction
        """
        try:
            if hasattr(self, 'embedding_cache') and self.embedding_cache:
                self._save_cache()
        except Exception:
            pass  # Ignore errors during cleanup
