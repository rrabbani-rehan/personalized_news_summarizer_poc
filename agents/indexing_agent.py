"""📚 Article Retrieval & Indexing Agent

@fileoverview Intelligent agent responsible for loading news articles, processing them into chunks,
             embedding them using Ollama, and managing the Chroma vector store for retrieval.

@module agents.indexing_agent
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This agent handles:
- 📰 News article loading from multiple sources (API + JSON fallback)
- 🔪 Text chunking with metadata preservation for better retrieval
- 🧠 Embedding generation using Ollama for semantic search
- 📁 Vector store management with Chroma for efficient similarity search
- 🔍 Retrieval functionality with relevance scoring and ranking
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

# Add project paths
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from loaders.news_api_loader import NewsAPILoader
from loaders.json_loader import JSONLoader
from vector_store.chroma_client import ChromaClient
from utils.text_chunker import TextChunker
from utils.embeddings import OllamaEmbeddings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IndexingAgent:
    """
    Article Retrieval & Indexing Agent
    
    @description Intelligent agent responsible for loading news articles, processing them into chunks,
                embedding them using Ollama, and managing the Chroma vector store for retrieval.
    
    @class IndexingAgent
    @memberof agents
    @since 1.0.0
    @version 1.0.0
    
    Responsibilities:
    - Load articles from various sources
    - Process and chunk articles for optimal retrieval  
    - Generate embeddings and store in vector database
    - Provide semantic search and retrieval functionality
    
    @example
    ```python
    # Initialize agent
    agent = IndexingAgent(collection_name="my_news")
    
    # Load and index articles
    articles = agent.load_articles(sources=["BBC", "Reuters"])
    indexed_count = agent.index_articles(articles)
    
    # Search for relevant articles
    results = agent.retrieve_articles("artificial intelligence", top_k=5)
    ```
    
    @see {@link NewsAPILoader} For API-based article loading
    @see {@link JSONLoader} For fallback article loading
    @see {@link ChromaClient} For vector storage operations
    @see {@link TextChunker} For article processing
    @see {@link OllamaEmbeddings} For embedding generation
    """
    
    def __init__(self, collection_name: str = "news_articles"):
        """
        Initialize the Indexing Agent
        
        @constructor
        @memberof IndexingAgent
        @since 1.0.0
        
        @param {string} collection_name - Name of the Chroma collection for storing articles (default: "news_articles")
        
        @throws {ImportError} When required dependencies are missing
        @throws {ConnectionError} When vector store connection fails
        @throws {ConfigurationError} When embeddings service is unavailable
        
        @example
        ```python
        # Default collection
        agent = IndexingAgent()
        
        # Custom collection name
        agent = IndexingAgent(collection_name="tech_news")
        ```
        
        @see {@link ChromaClient} For vector database initialization
        @see {@link OllamaEmbeddings} For embedding service setup
        """
        self.collection_name = collection_name
        
        # Initialize components
        self.news_api_loader = NewsAPILoader()
        self.json_loader = JSONLoader()
        self.text_chunker = TextChunker()
        self.embeddings = OllamaEmbeddings()
        self.chroma_client = ChromaClient(collection_name=collection_name)
        
        logger.info(f"Indexing Agent initialized with collection: {collection_name}")
    
    def load_articles(self, sources: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Load articles from multiple sources
        
        @method load_articles
        @memberof IndexingAgent
        @since 1.0.0
        
        @param {Array<string>|null} sources - Optional list of specific sources to load from
        
        @returns {Array<Object>} List of article dictionaries with metadata containing:
                                - title: Article headline
                                - content: Full article text
                                - source: News source name
                                - url: Article URL
                                - published_date: Publication timestamp
                                - description: Article summary
                                - author: Article author
                                - category: Article category
        
        @throws {NewsAPIError} When news API calls fail
        @throws {JSONLoadError} When JSON fallback loading fails
        @throws {ValidationError} When article validation fails
        
        @example
        ```python
        # Load from all available sources
        articles = agent.load_articles()
        
        # Load from specific sources
        articles = agent.load_articles(sources=["BBC", "Reuters", "TechCrunch"])
        ```
        
        @see {@link NewsAPILoader.load_articles} For API loading
        @see {@link JSONLoader.load_articles} For fallback loading
        """
        articles = []
        
        try:
            # Try API loader first
            logger.info("📰 Attempting to load articles from News API...")
            api_articles = self.news_api_loader.load_articles(sources=sources)
            if api_articles:
                articles.extend(api_articles)
                logger.info(f"✅ Loaded {len(api_articles)} articles from API")
        except Exception as e:
            logger.warning(f"⚠️ News API loading failed: {e}")
        
        # Always load from JSON as fallback or supplement
        try:
            logger.info("📄 Loading articles from JSON fallback...")
            json_articles = self.json_loader.load_articles()
            articles.extend(json_articles)
            logger.info(f"✅ Loaded {len(json_articles)} articles from JSON")
        except Exception as e:
            logger.error(f"❌ JSON loading failed: {e}")
        
        # Remove duplicates based on URL or title
        unique_articles = self._deduplicate_articles(articles)
        logger.info(f"📋 Total unique articles loaded: {len(unique_articles)}")
        
        return unique_articles
    
    def _deduplicate_articles(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate articles based on URL or title
        
        @param articles: List of articles to deduplicate
        @returns: List of unique articles
        """
        seen_urls = set()
        seen_titles = set()
        unique_articles = []
        
        for article in articles:
            url = article.get('url', '')
            title = article.get('title', '')
            
            # Check for duplicates
            if url and url in seen_urls:
                continue
            if title and title in seen_titles:
                continue
            
            # Add to unique list
            unique_articles.append(article)
            if url:
                seen_urls.add(url)
            if title:
                seen_titles.add(title)
        
        return unique_articles
    
    def process_articles(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process articles into chunks with embeddings
        
        @param articles: List of raw articles
        @returns: List of processed chunks with embeddings and metadata
        """
        all_chunks = []
        
        for i, article in enumerate(articles):
            try:
                # Extract text content
                content = article.get('content', '') or article.get('description', '')
                if not content:
                    logger.warning(f"Article {i+1} has no content, skipping")
                    continue
                
                # Create chunks
                chunks = self.text_chunker.chunk_text(
                    text=content,
                    metadata={
                        'title': article.get('title', 'Unknown Title'),
                        'source': article.get('source', 'Unknown Source'),
                        'url': article.get('url', ''),
                        'published_date': article.get('published_date', ''),
                        'author': article.get('author', ''),
                        'category': article.get('category', 'general')
                    }
                )
                
                # Generate embeddings for each chunk
                for chunk in chunks:
                    try:
                        embedding = self.embeddings.embed_query(chunk['content'])
                        chunk['embedding'] = embedding
                        all_chunks.append(chunk)
                    except Exception as e:
                        logger.warning(f"Failed to embed chunk from article {i+1}: {e}")
                        continue
                
                if i % 10 == 0 and i > 0:
                    logger.info(f"🔄 Processed {i+1}/{len(articles)} articles...")
                    
            except Exception as e:
                logger.error(f"Error processing article {i+1}: {e}")
                continue
        
        logger.info(f"✅ Generated {len(all_chunks)} chunks from {len(articles)} articles")
        return all_chunks
    
    def index_articles(self) -> Dict[str, Any]:
        """
        Complete indexing pipeline: load, process, and store articles
        
        @returns: Dictionary with indexing results and statistics
        """
        try:
            start_time = datetime.now()
            
            # Step 1: Load articles
            logger.info("🚀 Starting article indexing pipeline...")
            articles = self.load_articles()
            
            if not articles:
                return {
                    'success': False,
                    'error': 'No articles found to index',
                    'articles_count': 0,
                    'chunks_count': 0
                }
            
            # Step 2: Process articles into chunks
            logger.info("🔪 Processing articles into chunks...")
            chunks = self.process_articles(articles)
            
            if not chunks:
                return {
                    'success': False,
                    'error': 'No chunks generated from articles',
                    'articles_count': len(articles),
                    'chunks_count': 0
                }
            
            # Step 3: Store in vector database
            logger.info("📁 Storing chunks in vector database...")
            stored_count = self.chroma_client.add_documents(
                documents=[chunk['content'] for chunk in chunks],
                embeddings=[chunk['embedding'] for chunk in chunks],
                metadatas=[chunk['metadata'] for chunk in chunks],
                ids=[f"chunk_{i}_{hash(chunk['content'][:50])}" for i, chunk in enumerate(chunks)]
            )
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info(f"✅ Indexing completed in {duration:.2f} seconds")
            
            return {
                'success': True,
                'articles_count': len(articles),
                'chunks_count': stored_count,
                'duration_seconds': duration,
                'message': f'Successfully indexed {len(articles)} articles into {stored_count} chunks'
            }
            
        except Exception as e:
            logger.error(f"❌ Indexing failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'articles_count': 0,
                'chunks_count': 0
            }
    
    def retrieve(self, query: str, k: int = 8, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant article chunks based on semantic similarity
        
        @param query: Search query for semantic similarity
        @param k: Number of chunks to retrieve
        @param filters: Optional metadata filters
        @returns: List of relevant chunks with metadata and scores
        """
        try:
            logger.info(f"🔍 Retrieving {k} chunks for query: '{query[:50]}...'")
            
            # Generate query embedding
            query_embedding = self.embeddings.embed_query(query)
            
            # Search vector database
            results = self.chroma_client.query(
                query_embeddings=[query_embedding],
                n_results=k,
                where=filters
            )
            
            # Format results
            chunks = []
            if results and results['documents'] and results['documents'][0]:
                for i, (doc, metadata, distance) in enumerate(zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )):
                    chunks.append({
                        'content': doc,
                        'metadata': metadata,
                        'score': 1 - distance,  # Convert distance to similarity score
                        'rank': i + 1,
                        'title': metadata.get('title', 'Unknown Title'),
                        'source': metadata.get('source', 'Unknown Source'),
                        'url': metadata.get('url', ''),
                        'published_date': metadata.get('published_date', '')
                    })
            
            logger.info(f"✅ Retrieved {len(chunks)} relevant chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"❌ Retrieval failed: {e}")
            return []
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the current vector collection
        
        @returns: Dictionary with collection statistics
        """
        try:
            stats = self.chroma_client.get_collection_stats()
            return stats
        except Exception as e:
            logger.error(f"❌ Failed to get collection stats: {e}")
            return {'total_chunks': 0, 'total_articles': 0}
    
    def clear_collection(self) -> bool:
        """
        Clear all documents from the collection
        
        @returns: True if successful, False otherwise
        """
        try:
            success = self.chroma_client.clear_collection()
            if success:
                logger.info("✅ Collection cleared successfully")
            return success
        except Exception as e:
            logger.error(f"❌ Failed to clear collection: {e}")
            return False
