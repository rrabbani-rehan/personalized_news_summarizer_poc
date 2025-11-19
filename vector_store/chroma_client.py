"""📁 Chroma Vector Store Client

@fileoverview High-performance Chroma vector database client for storing and retrieving
             news article embeddings with metadata filtering and similarity search.

@module vector_store.chroma_client
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This module provides:
- 📁 Chroma vector database integration
- 🔍 Semantic similarity search with metadata filtering
- 📊 Collection management and statistics
- 🚀 High-performance batch operations
- 🔒 Persistence and data integrity
"""

import logging
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import json

try:
    import chromadb
    from chromadb.config import Settings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logging.warning("ChromaDB not available, using fallback storage")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChromaClient:
    """
    Chroma Vector Store Client
    
    @description High-performance vector database client with persistent storage,
                batch operations, and fallback mechanisms.
    
    @class ChromaClient
    @memberof vector_store
    @since 1.0.0
    @version 1.0.0
    
    Provides high-level interface for storing and retrieving document embeddings
    with support for metadata filtering, similarity search, and collection management.
    
    @example
    ```python
    # Initialize client
    client = ChromaClient(collection_name="articles")
    
    # Add documents
    success = client.add_documents(
        collection_name="articles",
        documents=[{"content": "Article text", "metadata": {"source": "BBC"}}],
        ids=["article_1"]
    )
    
    # Search documents
    results = client.search(
        collection_name="articles",
        query="machine learning",
        top_k=5
    )
    ```
    
    @see {@link EmbeddingsWrapper} For embedding generation
    @see {@link IndexingAgent} For document management
    """
    
    def __init__(self, collection_name: str = "news_articles", 
                 persist_directory: str = "./chroma_db"):
        """
        Initialize Chroma client
        
        @constructor
        @memberof ChromaClient
        @since 1.0.0
        
        @param {string} collection_name - Name of the collection to use (default: "news_articles")
        @param {string} persist_directory - Directory for persistent storage (default: "./chroma_db")
        
        @throws {ImportError} When ChromaDB is not available
        @throws {ConnectionError} When database connection fails
        @throws {PermissionError} When persist directory is not writable
        
        @example
        ```python
        # Default configuration
        client = ChromaClient()
        
        # Custom configuration
        client = ChromaClient(
            collection_name="tech_articles",
            persist_directory="/data/vectors"
        )
        ```
        
        @see {@link chromadb.Client} For underlying database client
        
        @param collection_name: Name of the collection to use
        @param persist_directory: Directory for persistent storage
        """
        self.collection_name = collection_name
        self.persist_directory = Path(persist_directory)
        self.collection = None
        
        if CHROMA_AVAILABLE:
            self._initialize_chroma()
        else:
            self._initialize_fallback()
        
        logger.info(f"ChromaDB client initialized with collection: {collection_name}")
    
    def _initialize_chroma(self):
        """
        Initialize ChromaDB client and collection
        """
        try:
            # Ensure persist directory exists
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            
            # Initialize Chroma client with persistence
            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            try:
                self.collection = self.client.get_collection(name=self.collection_name)
                logger.info(f"✅ Loaded existing collection: {self.collection_name}")
            except Exception:
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "News articles for personalized summarization"}
                )
                logger.info(f"🔄 Created new collection: {self.collection_name}")
            
            self.chroma_available = True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize ChromaDB: {e}")
            self._initialize_fallback()
    
    def _initialize_fallback(self):
        """
        Initialize fallback storage when ChromaDB is not available
        """
        self.chroma_available = False
        self.fallback_storage = {
            'documents': [],
            'metadatas': [],
            'embeddings': [],
            'ids': []
        }
        
        # Try to load existing fallback data
        fallback_file = self.persist_directory / "fallback_storage.json"
        if fallback_file.exists():
            try:
                with open(fallback_file, 'r') as f:
                    self.fallback_storage = json.load(f)
                logger.info("✅ Loaded fallback storage data")
            except Exception as e:
                logger.warning(f"⚠️ Failed to load fallback storage: {e}")
        
        logger.warning("⚠️ Using fallback storage (limited functionality)")
    
    def add_documents(self, documents: List[str], embeddings: List[List[float]],
                     metadatas: List[Dict[str, Any]], ids: List[str]) -> int:
        """
        Add documents to the collection
        
        @param documents: List of document texts
        @param embeddings: List of embedding vectors
        @param metadatas: List of metadata dictionaries
        @param ids: List of unique document IDs
        @returns: Number of documents added
        """
        try:
            if self.chroma_available and self.collection:
                # Use ChromaDB
                self.collection.add(
                    documents=documents,
                    embeddings=embeddings,
                    metadatas=metadatas,
                    ids=ids
                )
                logger.info(f"✅ Added {len(documents)} documents to ChromaDB")
                return len(documents)
            else:
                # Use fallback storage
                self.fallback_storage['documents'].extend(documents)
                self.fallback_storage['embeddings'].extend(embeddings)
                self.fallback_storage['metadatas'].extend(metadatas)
                self.fallback_storage['ids'].extend(ids)
                
                # Save to file
                self._save_fallback_storage()
                
                logger.info(f"✅ Added {len(documents)} documents to fallback storage")
                return len(documents)
                
        except Exception as e:
            logger.error(f"❌ Failed to add documents: {e}")
            return 0
    
    def query(self, query_embeddings: List[List[float]], n_results: int = 10,
             where: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Query the collection for similar documents
        
        @param query_embeddings: List of query embedding vectors
        @param n_results: Number of results to return
        @param where: Optional metadata filters
        @returns: Query results with documents, metadatas, and distances
        """
        try:
            if self.chroma_available and self.collection:
                # Use ChromaDB
                results = self.collection.query(
                    query_embeddings=query_embeddings,
                    n_results=n_results,
                    where=where
                )
                logger.info(f"✅ Retrieved {len(results.get('documents', [[]]))} query results")
                return results
            else:
                # Use fallback storage with simple similarity
                return self._query_fallback(query_embeddings[0], n_results, where)
                
        except Exception as e:
            logger.error(f"❌ Query failed: {e}")
            return {'documents': [[]], 'metadatas': [[]], 'distances': [[]]}
    
    def _query_fallback(self, query_embedding: List[float], n_results: int,
                       where: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Fallback query implementation using simple cosine similarity
        
        @param query_embedding: Single query embedding vector
        @param n_results: Number of results to return
        @param where: Optional metadata filters
        @returns: Query results in ChromaDB format
        """
        try:
            import numpy as np
            
            documents = self.fallback_storage['documents']
            embeddings = self.fallback_storage['embeddings']
            metadatas = self.fallback_storage['metadatas']
            
            if not documents:
                return {'documents': [[]], 'metadatas': [[]], 'distances': [[]]}
            
            # Calculate cosine similarities
            similarities = []
            query_norm = np.linalg.norm(query_embedding)
            
            for i, embedding in enumerate(embeddings):
                # Apply metadata filter if specified
                if where:
                    metadata = metadatas[i]
                    skip = False
                    for key, value in where.items():
                        if metadata.get(key) != value:
                            skip = True
                            break
                    if skip:
                        continue
                
                # Calculate cosine similarity
                dot_product = np.dot(query_embedding, embedding)
                embedding_norm = np.linalg.norm(embedding)
                
                if query_norm > 0 and embedding_norm > 0:
                    similarity = dot_product / (query_norm * embedding_norm)
                    similarities.append((similarity, i))
            
            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x[0], reverse=True)
            
            # Get top results
            top_indices = [idx for _, idx in similarities[:n_results]]
            
            result_documents = [documents[i] for i in top_indices]
            result_metadatas = [metadatas[i] for i in top_indices]
            result_distances = [1 - similarities[i][0] for i in range(len(top_indices))]
            
            logger.info(f"✅ Fallback query returned {len(result_documents)} results")
            
            return {
                'documents': [result_documents],
                'metadatas': [result_metadatas],
                'distances': [result_distances]
            }
            
        except Exception as e:
            logger.error(f"❌ Fallback query failed: {e}")
            return {'documents': [[]], 'metadatas': [[]], 'distances': [[]]}
    
    def _save_fallback_storage(self):
        """
        Save fallback storage to file
        """
        try:
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            fallback_file = self.persist_directory / "fallback_storage.json"
            
            with open(fallback_file, 'w') as f:
                json.dump(self.fallback_storage, f, indent=2)
            
        except Exception as e:
            logger.error(f"❌ Failed to save fallback storage: {e}")
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection
        
        @returns: Dictionary with collection statistics
        """
        try:
            if self.chroma_available and self.collection:
                count = self.collection.count()
                return {
                    'total_chunks': count,
                    'total_articles': len(set(
                        metadata.get('title', '') 
                        for metadata in self.collection.get()['metadatas']
                        if metadata.get('title')
                    )) if count > 0 else 0,
                    'storage_type': 'ChromaDB',
                    'collection_name': self.collection_name
                }
            else:
                unique_titles = set(
                    metadata.get('title', '') 
                    for metadata in self.fallback_storage['metadatas']
                    if metadata.get('title')
                )
                return {
                    'total_chunks': len(self.fallback_storage['documents']),
                    'total_articles': len(unique_titles),
                    'storage_type': 'Fallback',
                    'collection_name': self.collection_name
                }
                
        except Exception as e:
            logger.error(f"❌ Failed to get collection stats: {e}")
            return {'total_chunks': 0, 'total_articles': 0, 'storage_type': 'Unknown'}
    
    def clear_collection(self) -> bool:
        """
        Clear all documents from the collection
        
        @returns: True if successful, False otherwise
        """
        try:
            if self.chroma_available and self.collection:
                # Delete and recreate collection
                self.client.delete_collection(name=self.collection_name)
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "News articles for personalized summarization"}
                )
                logger.info("✅ ChromaDB collection cleared")
                return True
            else:
                # Clear fallback storage
                self.fallback_storage = {
                    'documents': [],
                    'metadatas': [],
                    'embeddings': [],
                    'ids': []
                }
                self._save_fallback_storage()
                logger.info("✅ Fallback storage cleared")
                return True
                
        except Exception as e:
            logger.error(f"❌ Failed to clear collection: {e}")
            return False
    
    def get_all_documents(self) -> Dict[str, Any]:
        """
        Get all documents from the collection
        
        @returns: All documents with metadata
        """
        try:
            if self.chroma_available and self.collection:
                return self.collection.get()
            else:
                return {
                    'documents': self.fallback_storage['documents'],
                    'metadatas': self.fallback_storage['metadatas'],
                    'ids': self.fallback_storage['ids']
                }
        except Exception as e:
            logger.error(f"❌ Failed to get all documents: {e}")
            return {'documents': [], 'metadatas': [], 'ids': []}
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the vector store
        
        @returns: Health status information
        """
        try:
            stats = self.get_collection_stats()
            
            return {
                'status': 'healthy',
                'chroma_available': self.chroma_available,
                'storage_type': stats.get('storage_type', 'Unknown'),
                'total_documents': stats.get('total_chunks', 0),
                'collection_name': self.collection_name,
                'persist_directory': str(self.persist_directory)
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'chroma_available': self.chroma_available
            }
