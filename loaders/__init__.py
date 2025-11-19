"""📰 News Loaders Package

@fileoverview News loading system with API integration and JSON fallback capabilities
             for reliable article data sourcing.

@module loaders
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This package provides:
- 🌐 News API integration for real-time article fetching
- 📄 JSON fallback loader for offline operation
- 🔄 Intelligent switching between data sources
- 📊 Unified article format and data validation
- 🎯 Source and topic filtering capabilities
"""

import logging
from typing import List, Dict, Any, Optional
from .news_api_loader import NewsAPILoader
from .json_loader import JSONLoader

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsLoaderManager:
    """
    News Loader Manager
    
    Coordinates between different news sources (API and JSON)
    to provide reliable article loading with automatic fallback.
    """
    
    def __init__(self, data_dir: str = "data", api_key: Optional[str] = None):
        """
        Initialize news loader manager
        
        @param data_dir: Directory for JSON data files
        @param api_key: Optional News API key
        """
        self.api_loader = NewsAPILoader(api_key=api_key)
        self.json_loader = JSONLoader(data_dir=data_dir)
        
        # Check availability
        self.api_available = self.api_loader.api_available
        
        logger.info(f"News loader manager initialized (API: {self.api_available})")
    
    def load_articles(self, sources: Optional[List[str]] = None,
                     topics: Optional[List[str]] = None,
                     max_articles: int = 50,
                     prefer_api: bool = True) -> List[Dict[str, Any]]:
        """
        Load articles with intelligent source selection
        
        @param sources: Optional source filter
        @param topics: Optional topic filter  
        @param max_articles: Maximum articles to return
        @param prefer_api: Whether to prefer API over JSON
        @returns: List of article dictionaries
        """
        articles = []
        
        try:
            # Try API first if available and preferred
            if prefer_api and self.api_available:
                logger.info("🌐 Attempting to load from News API...")
                articles = self.api_loader.load_articles(
                    sources=sources,
                    topics=topics,
                    max_articles=max_articles
                )
                
                if articles:
                    logger.info(f"✅ Successfully loaded {len(articles)} articles from API")
                    return articles
                else:
                    logger.warning("⚠️ API returned no articles, falling back to JSON")
            
            # Fall back to JSON loader
            logger.info("📄 Loading from JSON files...")
            articles = self.json_loader.load_articles(
                sources=sources,
                topics=topics,
                max_articles=max_articles
            )
            
            if articles:
                logger.info(f"✅ Successfully loaded {len(articles)} articles from JSON")
            else:
                logger.warning("⚠️ No articles found in any source")
            
            return articles
            
        except Exception as e:
            logger.error(f"❌ Article loading failed: {e}")
            return []
    
    def get_loader_status(self) -> Dict[str, Any]:
        """
        Get status of all loaders
        
        @returns: Comprehensive status information
        """
        return {
            'api_loader': {
                'available': self.api_available,
                'stats': self.api_loader.get_loader_stats()
            },
            'json_loader': {
                'available': True,
                'stats': self.json_loader.get_loader_stats()
            }
        }

# Export main classes
__all__ = ['NewsAPILoader', 'JSONLoader', 'NewsLoaderManager']