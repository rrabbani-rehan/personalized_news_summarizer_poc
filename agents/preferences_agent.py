"""🎛️ User Preferences Agent

@fileoverview Intelligent agent for managing user preferences, personalizing queries,
             and optimizing retrieval based on user-specific settings and behaviors.

@module agents.preferences_agent
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This agent handles:
- 🎯 User preference storage and management
- 🔍 Query optimization based on user settings
- 🚫 Content filtering and exclusion logic
- 📈 Source boosting and prioritization
- 🧠 Personalization logic for improved relevance
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PreferencesAgent:
    """
    User Preferences Agent
    
    @description Manages user preferences for news content, learns from user interactions,
                and optimizes content retrieval based on individual preferences.
    
    @class PreferencesAgent
    @memberof agents
    @since 1.0.0
    @version 1.0.0
    
    Responsibilities:
    - Store and manage user preferences
    - Transform user inputs into optimized queries
    - Apply content filtering and source boosting
    - Personalize retrieval based on user behavior
    
    @example
    ```python
    # Initialize preferences agent
    prefs_agent = PreferencesAgent()
    
    # Set user preferences
    prefs_agent.update_preferences({
        "interests": ["technology", "AI", "startups"],
        "sources": ["TechCrunch", "Wired", "ArsTechnica"],
        "categories": ["technology", "science"]
    })
    
    # Get personalized query
    enhanced_query = prefs_agent.enhance_query("machine learning")
    ```
    
    @see {@link IndexingAgent} For article retrieval
    @see {@link SummarizerAgent} For summary generation
    """
    
    def __init__(self, preferences_file: Optional[str] = None):
        """
        Initialize the Preferences Agent
        
        @constructor
        @memberof PreferencesAgent
        @since 1.0.0
        
        @param {string|null} preferences_file - Optional file path to store user preferences (default: "data/user_preferences.json")
        
        @throws {FileNotFoundError} When preferences directory cannot be created
        @throws {PermissionError} When preferences file is not writable
        @throws {JSONDecodeError} When existing preferences file is corrupted
        
        @example
        ```python
        # Default preferences file
        agent = PreferencesAgent()
        
        # Custom preferences file
        agent = PreferencesAgent(preferences_file="/custom/path/prefs.json")
        ```
        
        @see {@link PreferencesAgent.load_preferences} For loading existing preferences
        @see {@link PreferencesAgent.save_preferences} For persisting preferences
        """
        self.preferences_file = preferences_file or "data/user_preferences.json"
        self.default_preferences = {
            'preferred_sources': [],
            'exclude_keywords': [],
            'summary_length': 'Medium',
            'topics_of_interest': [],
            'source_boost_factor': 1.2,
            'content_filters': {
                'min_content_length': 100,
                'max_age_days': 30
            }
        }
        
        # Load existing preferences
        self.user_preferences = self._load_preferences()
        
        logger.info("User Preferences Agent initialized")
    
    def _load_preferences(self) -> Dict[str, Any]:
        """
        Load user preferences from file or create defaults
        
        @returns: User preferences dictionary
        """
        try:
            # Ensure data directory exists
            Path(self.preferences_file).parent.mkdir(parents=True, exist_ok=True)
            
            if Path(self.preferences_file).exists():
                with open(self.preferences_file, 'r') as f:
                    preferences = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    merged_prefs = self.default_preferences.copy()
                    merged_prefs.update(preferences)
                    logger.info("✅ Loaded user preferences from file")
                    return merged_prefs
        except Exception as e:
            logger.warning(f"⚠️ Failed to load preferences: {e}")
        
        # Return defaults if loading fails
        logger.info("🎯 Using default preferences")
        return self.default_preferences.copy()
    
    def _save_preferences(self) -> bool:
        """
        Save current preferences to file
        
        @returns: True if successful, False otherwise
        """
        try:
            # Ensure directory exists
            Path(self.preferences_file).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.preferences_file, 'w') as f:
                json.dump(self.user_preferences, f, indent=2)
            
            logger.info("✅ Preferences saved successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to save preferences: {e}")
            return False
    
    def update_preferences(self, new_preferences: Dict[str, Any]) -> bool:
        """
        Update user preferences with new settings
        
        @param new_preferences: Dictionary of new preference values
        @returns: True if successful, False otherwise
        """
        try:
            # Update preferences
            self.user_preferences.update(new_preferences)
            
            # Add timestamp
            self.user_preferences['last_updated'] = datetime.now().isoformat()
            
            # Save to file
            success = self._save_preferences()
            
            if success:
                logger.info("✅ User preferences updated successfully")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Failed to update preferences: {e}")
            return False
    
    def get_user_query(self, topics: List[str], summary_length: str, 
                      preferences: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform user input into optimized query configuration
        
        @param topics: List of user topics
        @param summary_length: Desired summary length
        @param preferences: Session-specific preferences
        @returns: Optimized query configuration
        """
        try:
            logger.info(f"🎯 Processing user query for topics: {topics}")
            
            # Merge session preferences with stored preferences
            merged_prefs = self.user_preferences.copy()
            merged_prefs.update(preferences)
            
            # Build enhanced query
            query_parts = []
            
            # Add main topics
            query_parts.extend(topics)
            
            # Add related terms based on preferences
            for topic in topics:
                related_terms = self._get_related_terms(topic)
                query_parts.extend(related_terms)
            
            # Create optimized query string
            query = " ".join(query_parts)
            
            # Build filters for retrieval
            filters = self._build_retrieval_filters(merged_prefs)
            
            # Calculate boost factors
            boost_config = self._calculate_boost_factors(merged_prefs)
            
            query_config = {
                'query': query,
                'filters': filters,
                'boost_config': boost_config,
                'summary_length': summary_length,
                'topics': topics,
                'preferences_applied': True,
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"✅ Generated optimized query configuration")
            return query_config
            
        except Exception as e:
            logger.error(f"❌ Failed to generate user query: {e}")
            # Return basic query as fallback
            return {
                'query': " ".join(topics),
                'filters': {},
                'boost_config': {},
                'summary_length': summary_length,
                'topics': topics,
                'preferences_applied': False
            }
    
    def _get_related_terms(self, topic: str) -> List[str]:
        """
        Get related terms for a topic to improve retrieval
        
        @param topic: Main topic
        @returns: List of related terms
        """
        # Simple keyword expansion - in production, this could use word embeddings
        related_terms_map = {
            'artificial intelligence': ['AI', 'machine learning', 'deep learning', 'neural networks'],
            'machine learning': ['AI', 'artificial intelligence', 'algorithms', 'data science'],
            'climate change': ['global warming', 'environment', 'sustainability', 'carbon emissions'],
            'technology': ['tech', 'innovation', 'digital', 'software', 'hardware'],
            'politics': ['government', 'election', 'policy', 'democracy'],
            'sports': ['athletics', 'competition', 'championship', 'tournament'],
            'health': ['medicine', 'healthcare', 'wellness', 'medical'],
            'business': ['economy', 'finance', 'market', 'corporate'],
            'science': ['research', 'discovery', 'study', 'experiment']
        }
        
        topic_lower = topic.lower()
        related = related_terms_map.get(topic_lower, [])
        
        # Also check for partial matches
        for key, values in related_terms_map.items():
            if topic_lower in key or key in topic_lower:
                related.extend(values)
        
        return list(set(related))  # Remove duplicates
    
    def _build_retrieval_filters(self, preferences: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build metadata filters for retrieval
        
        @param preferences: User preferences
        @returns: Filter configuration for vector search
        """
        filters = {}
        
        # Source filtering
        preferred_sources = preferences.get('preferred_sources', [])
        if preferred_sources:
            # In a more sophisticated implementation, this would be used
            # to boost scores rather than hard filter
            pass
        
        # Content length filtering
        content_filters = preferences.get('content_filters', {})
        min_length = content_filters.get('min_content_length', 0)
        if min_length > 0:
            # This would need to be implemented in the vector store
            pass
        
        return filters
    
    def _calculate_boost_factors(self, preferences: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate boost factors for different sources and content types
        
        @param preferences: User preferences
        @returns: Boost configuration
        """
        boost_config = {}
        
        # Source boosting
        preferred_sources = preferences.get('preferred_sources', [])
        boost_factor = preferences.get('source_boost_factor', 1.2)
        
        if preferred_sources:
            boost_config['preferred_sources'] = {
                source: boost_factor for source in preferred_sources
            }
        
        # Topic boosting based on interest history
        topics_of_interest = preferences.get('topics_of_interest', [])
        if topics_of_interest:
            boost_config['topics_of_interest'] = {
                topic: 1.1 for topic in topics_of_interest
            }
        
        return boost_config
    
    def apply_content_filters(self, chunks: List[Dict[str, Any]], 
                            preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Apply content filtering based on user preferences
        
        @param chunks: List of retrieved chunks
        @param preferences: User preferences
        @returns: Filtered list of chunks
        """
        try:
            filtered_chunks = []
            exclude_keywords = preferences.get('exclude_keywords', [])
            
            for chunk in chunks:
                # Check for excluded keywords
                content = chunk.get('content', '').lower()
                title = chunk.get('title', '').lower()
                
                should_exclude = False
                for keyword in exclude_keywords:
                    if keyword.lower() in content or keyword.lower() in title:
                        should_exclude = True
                        break
                
                if not should_exclude:
                    filtered_chunks.append(chunk)
            
            if len(filtered_chunks) < len(chunks):
                excluded_count = len(chunks) - len(filtered_chunks)
                logger.info(f"🚫 Filtered out {excluded_count} chunks based on exclusion keywords")
            
            return filtered_chunks
            
        except Exception as e:
            logger.error(f"❌ Content filtering failed: {e}")
            return chunks  # Return original chunks if filtering fails
    
    def boost_preferred_sources(self, chunks: List[Dict[str, Any]], 
                              preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Boost scores for chunks from preferred sources
        
        @param chunks: List of chunks with scores
        @param preferences: User preferences
        @returns: Chunks with adjusted scores
        """
        try:
            preferred_sources = preferences.get('preferred_sources', [])
            boost_factor = preferences.get('source_boost_factor', 1.2)
            
            if not preferred_sources:
                return chunks
            
            boosted_chunks = []
            boosted_count = 0
            
            for chunk in chunks:
                chunk_copy = chunk.copy()
                source = chunk.get('source', '').lower()
                
                # Check if source should be boosted
                for preferred in preferred_sources:
                    if preferred.lower() in source:
                        original_score = chunk_copy.get('score', 0)
                        chunk_copy['score'] = min(original_score * boost_factor, 1.0)
                        chunk_copy['boosted'] = True
                        boosted_count += 1
                        break
                
                boosted_chunks.append(chunk_copy)
            
            # Re-sort by score
            boosted_chunks.sort(key=lambda x: x.get('score', 0), reverse=True)
            
            if boosted_count > 0:
                logger.info(f"📈 Boosted {boosted_count} chunks from preferred sources")
            
            return boosted_chunks
            
        except Exception as e:
            logger.error(f"❌ Source boosting failed: {e}")
            return chunks
    
    def learn_from_interaction(self, topics: List[str], selected_sources: List[str],
                             feedback_score: Optional[float] = None) -> bool:
        """
        Learn from user interactions to improve future recommendations
        
        @param topics: Topics user searched for
        @param selected_sources: Sources user engaged with
        @param feedback_score: Optional user feedback score
        @returns: True if learning was successful
        """
        try:
            # Update topics of interest
            current_topics = set(self.user_preferences.get('topics_of_interest', []))
            current_topics.update([topic.lower() for topic in topics])
            self.user_preferences['topics_of_interest'] = list(current_topics)
            
            # Update preferred sources based on engagement
            if selected_sources:
                current_sources = set(self.user_preferences.get('preferred_sources', []))
                current_sources.update(selected_sources)
                self.user_preferences['preferred_sources'] = list(current_sources)
            
            # Update interaction history
            if 'interaction_history' not in self.user_preferences:
                self.user_preferences['interaction_history'] = []
            
            interaction = {
                'timestamp': datetime.now().isoformat(),
                'topics': topics,
                'sources': selected_sources,
                'feedback_score': feedback_score
            }
            
            self.user_preferences['interaction_history'].append(interaction)
            
            # Keep only last 100 interactions
            self.user_preferences['interaction_history'] = \
                self.user_preferences['interaction_history'][-100:]
            
            # Save updated preferences
            success = self._save_preferences()
            
            if success:
                logger.info("✅ Learning from user interaction completed")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Failed to learn from interaction: {e}")
            return False
    
    def get_preferences_summary(self) -> Dict[str, Any]:
        """
        Get a summary of current user preferences
        
        @returns: Preferences summary
        """
        return {
            'preferred_sources': self.user_preferences.get('preferred_sources', []),
            'exclude_keywords': self.user_preferences.get('exclude_keywords', []),
            'topics_of_interest': self.user_preferences.get('topics_of_interest', []),
            'summary_length': self.user_preferences.get('summary_length', 'Medium'),
            'total_interactions': len(self.user_preferences.get('interaction_history', [])),
            'last_updated': self.user_preferences.get('last_updated', 'Never')
        }
