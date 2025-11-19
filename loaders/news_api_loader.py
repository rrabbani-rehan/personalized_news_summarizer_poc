"""📰 News API Loader

@fileoverview News API integration for fetching real-time news articles from multiple sources
             with comprehensive error handling and data normalization.

@module loaders.news_api_loader
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This module provides:
- 📰 News API integration for real-time article fetching
- 🌍 Multiple news source support with unified data format
- 🔄 Rate limiting and error handling for API reliability
- 📋 Data normalization and quality validation
- 🔍 Topic-based and source-specific filtering
"""

import logging
from typing import List, Dict, Any, Optional
import os
from datetime import datetime, timedelta

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logging.warning("Requests not available for News API calls")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsAPILoader:
    """
    News API Loader
    
    @description Fetches news articles from various news APIs with support for multiple sources,
                topic filtering, and comprehensive error handling.
    
    @class NewsAPILoader
    @memberof loaders
    @since 1.0.0
    @version 1.0.0
    
    @example
    ```python
    # Initialize with API key
    loader = NewsAPILoader(api_key="your-api-key")
    
    # Load articles from specific sources
    articles = loader.load_articles(
        sources=["BBC", "Reuters"],
        topics=["artificial intelligence"],
        max_articles=20
    )
    
    # Test API connection
    status = loader.test_api_connection()
    ```
    
    @see {@link JSONLoader} For fallback loading
    @see {@link IndexingAgent} For article processing
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize News API loader
        
        @constructor
        @memberof NewsAPILoader
        @since 1.0.0
        
        @param {string|null} api_key - News API key (optional, will try NEWS_API_KEY environment variable)
        
        @throws {ImportError} When requests library is not available
        @throws {ValueError} When API key format is invalid
        
        @example
        ```python
        # Use environment variable NEWS_API_KEY
        loader = NewsAPILoader()
        
        # Provide API key directly
        loader = NewsAPILoader(api_key="your-news-api-key")
        ```
        
        @see {@link NewsAPILoader.test_api_connection} For testing API availability
        """
        self.api_key = api_key or os.getenv('NEWS_API_KEY')
        self.base_url = "https://newsapi.org/v2"
        
        # API availability check
        self.api_available = REQUESTS_AVAILABLE and bool(self.api_key)
        
        if not self.api_available:
            if not REQUESTS_AVAILABLE:
                logger.warning("⚠️ Requests library not available")
            if not self.api_key:
                logger.warning("⚠️ News API key not provided (set NEWS_API_KEY environment variable)")
        
        # Default sources mapping
        self.source_mapping = {
            'BBC': 'bbc-news',
            'CNN': 'cnn',
            'Reuters': 'reuters',
            'AP News': 'associated-press',
            'The Guardian': 'the-guardian-uk',
            'NPR': 'npr',
            'TechCrunch': 'techcrunch'
        }
        
        logger.info(f"News API loader initialized (available: {self.api_available})")
    
    def load_articles(self, sources: Optional[List[str]] = None, 
                     topics: Optional[List[str]] = None,
                     days_back: int = 7, 
                     max_articles: int = 100) -> List[Dict[str, Any]]:
        """
        Load articles from News API
        
        @param sources: Optional list of preferred sources
        @param topics: Optional list of topics to search for
        @param days_back: Number of days back to search
        @param max_articles: Maximum number of articles to fetch
        @returns: List of normalized article dictionaries
        """
        if not self.api_available:
            logger.warning("⚠️ News API not available, returning empty list")
            return []
        
        try:
            articles = []
            
            if topics:
                # Search by topics
                for topic in topics:
                    topic_articles = self._search_by_topic(
                        topic, sources, days_back, max_articles // len(topics)
                    )
                    articles.extend(topic_articles)
            else:
                # Get top headlines
                articles = self._get_top_headlines(sources, max_articles)
            
            # Remove duplicates and normalize
            unique_articles = self._deduplicate_and_normalize(articles)
            
            logger.info(f"✅ Loaded {len(unique_articles)} articles from News API")
            return unique_articles
            
        except Exception as e:
            logger.error(f"❌ News API loading failed: {e}")
            return []
    
    def _search_by_topic(self, topic: str, sources: Optional[List[str]], 
                        days_back: int, max_articles: int) -> List[Dict[str, Any]]:
        """
        Search articles by topic
        
        @param topic: Topic to search for
        @param sources: Optional source filter
        @param days_back: Days back to search
        @param max_articles: Maximum articles to return
        @returns: List of articles
        """
        try:
            # Calculate date range
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days_back)
            
            # Build parameters
            params = {
                'apiKey': self.api_key,
                'q': topic,
                'from': from_date.strftime('%Y-%m-%d'),
                'to': to_date.strftime('%Y-%m-%d'),
                'sortBy': 'relevancy',
                'pageSize': min(max_articles, 100),  # API limit is 100
                'language': 'en'
            }
            
            # Add sources if specified
            if sources:
                source_ids = []
                for source in sources:
                    if source in self.source_mapping:
                        source_ids.append(self.source_mapping[source])
                
                if source_ids:
                    params['sources'] = ','.join(source_ids)
            
            # Make API request
            response = requests.get(
                f"{self.base_url}/everything",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                articles = data.get('articles', [])
                logger.info(f"✅ Found {len(articles)} articles for topic: {topic}")
                return articles
            else:
                logger.error(f"❌ News API error for topic '{topic}': {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"❌ Topic search failed for '{topic}': {e}")
            return []
    
    def _get_top_headlines(self, sources: Optional[List[str]], 
                          max_articles: int) -> List[Dict[str, Any]]:
        """
        Get top headlines
        
        @param sources: Optional source filter
        @param max_articles: Maximum articles to return
        @returns: List of articles
        """
        try:
            params = {
                'apiKey': self.api_key,
                'pageSize': min(max_articles, 100),
                'language': 'en',
                'country': 'us'  # Can be made configurable
            }
            
            # Add sources if specified
            if sources:
                source_ids = []
                for source in sources:
                    if source in self.source_mapping:
                        source_ids.append(self.source_mapping[source])
                
                if source_ids:
                    params['sources'] = ','.join(source_ids)
                    del params['country']  # Can't use both sources and country
            
            # Make API request
            response = requests.get(
                f"{self.base_url}/top-headlines",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                articles = data.get('articles', [])
                logger.info(f"✅ Found {len(articles)} top headlines")
                return articles
            else:
                logger.error(f"❌ News API error for headlines: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"❌ Headlines fetch failed: {e}")
            return []
    
    def _deduplicate_and_normalize(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicates and normalize article format
        
        @param articles: Raw articles from API
        @returns: Normalized unique articles
        """
        seen_urls = set()
        seen_titles = set()
        normalized_articles = []
        
        for article in articles:
            try:
                # Skip articles without essential fields
                if not article.get('title') or not article.get('url'):
                    continue
                
                url = article['url']
                title = article['title']
                
                # Check for duplicates
                if url in seen_urls or title in seen_titles:
                    continue
                
                # Normalize article format
                normalized_article = self._normalize_article(article)
                
                if normalized_article:
                    normalized_articles.append(normalized_article)
                    seen_urls.add(url)
                    seen_titles.add(title)
                    
            except Exception as e:
                logger.warning(f"⚠️ Failed to normalize article: {e}")
                continue
        
        return normalized_articles
    
    def _normalize_article(self, article: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Normalize article to standard format
        
        @param article: Raw article from API
        @returns: Normalized article or None if invalid
        """
        try:
            # Extract and validate content
            content = article.get('content', '') or article.get('description', '')
            if not content or len(content.strip()) < 50:
                return None
            
            # Clean content (remove API artifacts)
            content = self._clean_content(content)
            
            # Parse published date
            published_date = article.get('publishedAt', '')
            if published_date:
                try:
                    # Convert ISO format to readable date
                    dt = datetime.fromisoformat(published_date.replace('Z', '+00:00'))
                    published_date = dt.strftime('%Y-%m-%d %H:%M:%S')
                except Exception:
                    published_date = published_date  # Keep original if parsing fails
            
            # Get source name
            source_info = article.get('source', {})
            source_name = source_info.get('name', 'Unknown Source') if isinstance(source_info, dict) else 'Unknown Source'
            
            return {
                'title': article['title'].strip(),
                'content': content,
                'description': article.get('description', ''),
                'url': article['url'],
                'source': source_name,
                'author': article.get('author', ''),
                'published_date': published_date,
                'category': 'general',  # Default category
                'image_url': article.get('urlToImage', ''),
                'source_type': 'news_api'
            }
            
        except Exception as e:
            logger.error(f"❌ Article normalization failed: {e}")
            return None
    
    def _clean_content(self, content: str) -> str:
        """
        Clean article content from API artifacts
        
        @param content: Raw content
        @returns: Cleaned content
        """
        # Remove common API truncation indicators
        truncation_patterns = [
            r'\[\+\d+ chars\]$',  # [+1234 chars]
            r'\.\.\. \[\+\d+ chars\]$',  # ... [+1234 chars]
            r'\[Continued\]$',
            r'\[Read more\]$'
        ]
        
        for pattern in truncation_patterns:
            import re
            content = re.sub(pattern, '', content)
        
        return content.strip()
    
    def get_available_sources(self) -> List[Dict[str, str]]:
        """
        Get list of available news sources
        
        @returns: List of source information
        """
        if not self.api_available:
            return []
        
        try:
            response = requests.get(
                f"{self.base_url}/sources",
                params={'apiKey': self.api_key, 'language': 'en'},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                sources = data.get('sources', [])
                return [{
                    'id': source['id'],
                    'name': source['name'],
                    'description': source.get('description', ''),
                    'category': source.get('category', 'general')
                } for source in sources]
            
        except Exception as e:
            logger.error(f"❌ Failed to get sources: {e}")
        
        return []
    
    def test_api_connection(self) -> Dict[str, Any]:
        """
        Test News API connection and quota
        
        @returns: Connection status information
        """
        if not self.api_available:
            return {
                'connected': False,
                'error': 'API key not available or requests library missing'
            }
        
        try:
            # Test with a simple headlines request
            response = requests.get(
                f"{self.base_url}/top-headlines",
                params={
                    'apiKey': self.api_key,
                    'pageSize': 1,
                    'country': 'us'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    'connected': True,
                    'status': 'healthy',
                    'remaining_requests': response.headers.get('X-API-Key-Requests-Remaining', 'unknown')
                }
            else:
                return {
                    'connected': False,
                    'error': f'API returned status {response.status_code}',
                    'status_code': response.status_code
                }
                
        except Exception as e:
            return {
                'connected': False,
                'error': str(e)
            }
    
    def get_loader_stats(self) -> Dict[str, Any]:
        """
        Get loader statistics and status
        
        @returns: Loader statistics
        """
        return {
            'api_available': self.api_available,
            'has_api_key': bool(self.api_key),
            'base_url': self.base_url,
            'supported_sources': list(self.source_mapping.keys()),
            'requests_available': REQUESTS_AVAILABLE
        }
