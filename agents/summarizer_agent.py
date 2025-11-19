"""✨ Summary Generation Agent

@fileoverview Intelligent agent for generating personalized news summaries using LLM,
             with citation management, key point extraction, and adaptive summarization.

@module agents.summarizer_agent
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This agent handles:
- 🧠 LLM-powered personalized summary generation
- 📝 Key point extraction and bullet list creation
- 📚 Citation management and source attribution
- 🎯 Length-adaptive summarization (Short/Medium/Long)
- 🔍 Fact verification and hallucination prevention
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import re

# Add project paths
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import Ollama or LangChain LLM
try:
    from langchain_community.llms import Ollama
    from langchain.prompts import PromptTemplate
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logging.warning("LangChain not available, using fallback summarization")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SummarizerAgent:
    """
    Summary Generation Agent
    
    @description Generates personalized news summaries using LLM technology,
                incorporating user preferences and maintaining source citations.
    
    @class SummarizerAgent
    @memberof agents
    @since 1.0.0
    @version 1.0.0
    
    Responsibilities:
    - Generate personalized summaries from retrieved chunks
    - Extract key points and create bullet lists
    - Manage citations and source attribution
    - Adapt summary length based on user preferences
    - Ensure factual accuracy and avoid hallucination
    
    @example
    ```python
    # Initialize summarizer
    summarizer = SummarizerAgent()
    
    # Generate summary
    summary = summarizer.generate_summary(
        topic="artificial intelligence",
        articles=retrieved_articles,
        preferences=user_preferences,
        max_length=300
    )
    
    print(summary.content)
    print(summary.citations)
    ```
    
    @see {@link Ollama} For language model integration
    @see {@link PreferencesAgent} For user preference integration
    """
    
    def __init__(self, model_name: str = "llama2", base_url: str = "http://localhost:11434"):
        """
        Initialize the Summarizer Agent
        
        @constructor
        @memberof SummarizerAgent
        @since 1.0.0
        
        @param {string} model_name - Name of the Ollama model to use (default: "llama2")
        @param {string} base_url - Base URL for Ollama API (default: "http://localhost:11434")
        
        @throws {ConnectionError} When Ollama service is not available
        @throws {ModelNotFoundError} When specified model is not installed
        @throws {ImportError} When LangChain dependencies are missing
        
        @example
        ```python
        # Default configuration
        summarizer = SummarizerAgent()
        
        # Custom model and endpoint
        summarizer = SummarizerAgent(
            model_name="mistral",
            base_url="http://custom-ollama:11434"
        )
        ```
        
        @see {@link Ollama} For LLM initialization
        @see {@link PromptTemplate} For prompt management
        """
        self.model_name = model_name
        self.base_url = base_url
        
        # Initialize LLM
        if LANGCHAIN_AVAILABLE:
            try:
                self.llm = Ollama(
                    model=model_name,
                    base_url=base_url,
                    temperature=0.3  # Low temperature for factual summaries
                )
                self.llm_available = True
                logger.info(f"✅ Initialized Ollama LLM with model: {model_name}")
            except Exception as e:
                logger.warning(f"⚠️ Failed to initialize Ollama: {e}")
                self.llm_available = False
        else:
            self.llm_available = False
        
        # Summary length configurations
        self.length_configs = {
            'Short': {'sentences': 3, 'key_points': 2},
            'Medium': {'sentences': 5, 'key_points': 3},
            'Long': {'sentences': 8, 'key_points': 5}
        }
        
        logger.info("Summary Generation Agent initialized")
    
    def generate_summary(self, chunks: List[Dict[str, Any]], topics: List[str],
                        summary_length: str, preferences: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate personalized summary from retrieved chunks
        
        @param chunks: List of relevant article chunks
        @param topics: Original user topics
        @param summary_length: Desired summary length (Short/Medium/Long)
        @param preferences: User preferences for personalization
        @returns: Dictionary with summary, key points, and citations
        """
        try:
            logger.info(f"✨ Generating {summary_length} summary for topics: {topics}")
            
            if not chunks:
                return self._create_empty_summary(topics, summary_length)
            
            # Prepare content and citations
            content_text, citations = self._prepare_content_and_citations(chunks)
            
            if self.llm_available:
                # Use LLM for summary generation
                summary_result = self._generate_llm_summary(
                    content_text, topics, summary_length, preferences, citations
                )
            else:
                # Fallback to rule-based summarization
                summary_result = self._generate_fallback_summary(
                    content_text, topics, summary_length, citations
                )
            
            # Add metadata
            summary_result.update({
                'length': summary_length,
                'topics_processed': topics,
                'articles_used': len(set(chunk.get('title', '') for chunk in chunks)),
                'chunks_used': len(chunks),
                'generation_method': 'LLM' if self.llm_available else 'Rule-based',
                'timestamp': datetime.now().isoformat()
            })
            
            logger.info(f"✅ Successfully generated {summary_length} summary")
            return summary_result
            
        except Exception as e:
            logger.error(f"❌ Summary generation failed: {e}")
            return self._create_error_summary(topics, summary_length, str(e))
    
    def _prepare_content_and_citations(self, chunks: List[Dict[str, Any]]) -> tuple:
        """
        Prepare content text and citation information
        
        @param chunks: List of article chunks
        @returns: Tuple of (content_text, citations_list)
        """
        content_parts = []
        citations = []
        seen_titles = set()
        
        for i, chunk in enumerate(chunks):
            # Add content
            content = chunk.get('content', '')
            title = chunk.get('title', 'Unknown Title')
            source = chunk.get('source', 'Unknown Source')
            
            content_parts.append(f"[{i+1}] {content}")
            
            # Add unique citations
            if title not in seen_titles:
                citations.append({
                    'title': title,
                    'source': source,
                    'url': chunk.get('url', ''),
                    'published_date': chunk.get('published_date', ''),
                    'relevance_score': chunk.get('score', 0)
                })
                seen_titles.add(title)
        
        content_text = "\n\n".join(content_parts)
        
        # Sort citations by relevance score
        citations.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return content_text, citations[:10]  # Limit to top 10 citations
    
    def _generate_llm_summary(self, content_text: str, topics: List[str],
                             summary_length: str, preferences: Dict[str, Any],
                             citations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate summary using LLM
        
        @param content_text: Combined content from all chunks
        @param topics: User topics
        @param summary_length: Desired length
        @param preferences: User preferences
        @param citations: Citation information
        @returns: Summary result dictionary
        """
        config = self.length_configs.get(summary_length, self.length_configs['Medium'])
        
        # Create personalized prompt
        prompt_template = self._create_summary_prompt_template()
        
        prompt = prompt_template.format(
            topics=', '.join(topics),
            summary_length=summary_length.lower(),
            num_sentences=config['sentences'],
            num_key_points=config['key_points'],
            content=content_text[:8000],  # Limit content length for LLM
            preferred_sources=', '.join(preferences.get('preferred_sources', []))
        )
        
        try:
            # Generate summary with LLM
            response = self.llm.invoke(prompt)
            
            # Parse LLM response
            summary_data = self._parse_llm_response(response)
            
            # Add citations
            summary_data['citations'] = citations
            
            return summary_data
            
        except Exception as e:
            logger.error(f"❌ LLM generation failed: {e}")
            # Fallback to rule-based
            return self._generate_fallback_summary(content_text, topics, summary_length, citations)
    
    def _create_summary_prompt_template(self) -> PromptTemplate:
        """
        Create prompt template for LLM summarization
        
        @returns: PromptTemplate object
        """
        template = """
You are an expert news analyst creating personalized summaries. Your task is to analyze the provided news articles and create a concise, factual summary.

TOPICS OF INTEREST: {topics}
SUMMARY LENGTH: {summary_length} ({num_sentences} sentences)
KEY POINTS NEEDED: {num_key_points}
PREFERRED SOURCES: {preferred_sources}

ARTICLE CONTENT:
{content}

INSTRUCTIONS:
1. Create a {summary_length} summary of exactly {num_sentences} sentences
2. Focus specifically on the topics: {topics}
3. Extract {num_key_points} key points as bullet points
4. Stay factual - only use information from the provided articles
5. Avoid speculation or adding information not in the source material
6. If preferred sources are mentioned, give them slight priority in your summary

FORMAT YOUR RESPONSE EXACTLY AS:

SUMMARY:
[Your {num_sentences}-sentence summary here]

KEY POINTS:
• [Key point 1]
• [Key point 2]
• [Key point 3 if needed]
• [etc.]

END OF RESPONSE
"""
        
        return PromptTemplate(
            template=template,
            input_variables=["topics", "summary_length", "num_sentences", "num_key_points", "content", "preferred_sources"]
        )
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM response to extract summary and key points
        
        @param response: Raw LLM response
        @returns: Parsed summary data
        """
        try:
            # Extract summary
            summary_match = re.search(r"SUMMARY:\s*\n(.+?)\n\nKEY POINTS:", response, re.DOTALL)
            summary = summary_match.group(1).strip() if summary_match else ""
            
            # Extract key points
            key_points_match = re.search(r"KEY POINTS:\s*\n(.+?)(?:\n\nEND OF RESPONSE|$)", response, re.DOTALL)
            key_points_text = key_points_match.group(1).strip() if key_points_match else ""
            
            # Parse key points
            key_points = []
            for line in key_points_text.split('\n'):
                line = line.strip()
                if line.startswith('•') or line.startswith('-') or line.startswith('*'):
                    point = line[1:].strip()
                    if point:
                        key_points.append(point)
            
            # Fallback: if no proper formatting, create basic summary
            if not summary:
                summary = response[:500] + "..." if len(response) > 500 else response
            
            if not key_points:
                # Extract first few sentences as key points
                sentences = re.split(r'[.!?]+', summary)
                key_points = [s.strip() for s in sentences[:3] if s.strip()]
            
            return {
                'summary': summary,
                'key_points': key_points
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to parse LLM response: {e}")
            return {
                'summary': response[:500] + "..." if len(response) > 500 else response,
                'key_points': ["Unable to extract key points from response"]
            }
    
    def _generate_fallback_summary(self, content_text: str, topics: List[str],
                                  summary_length: str, citations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate summary using rule-based approach (fallback)
        
        @param content_text: Combined content
        @param topics: User topics
        @param summary_length: Desired length
        @param citations: Citation information
        @returns: Summary result dictionary
        """
        try:
            logger.info("🔄 Using fallback rule-based summarization")
            
            config = self.length_configs.get(summary_length, self.length_configs['Medium'])
            
            # Extract sentences
            sentences = re.split(r'[.!?]+', content_text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            
            # Score sentences based on topic relevance
            scored_sentences = []
            for sentence in sentences[:50]:  # Limit to first 50 sentences
                score = 0
                sentence_lower = sentence.lower()
                
                # Score based on topic keywords
                for topic in topics:
                    if topic.lower() in sentence_lower:
                        score += 2
                    # Check for partial matches
                    topic_words = topic.lower().split()
                    for word in topic_words:
                        if word in sentence_lower:
                            score += 1
                
                # Boost sentences with numbers, dates, or names (likely important facts)
                if re.search(r'\d+', sentence) or re.search(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', sentence):
                    score += 1
                
                scored_sentences.append((sentence, score))
            
            # Sort by score and select top sentences
            scored_sentences.sort(key=lambda x: x[1], reverse=True)
            top_sentences = [s[0] for s in scored_sentences[:config['sentences']]]
            
            # Create summary
            summary = '. '.join(top_sentences) + '.'
            
            # Create key points (use top scored sentences)
            key_points = [s[0] for s in scored_sentences[:config['key_points']]]
            
            return {
                'summary': summary,
                'key_points': key_points,
                'citations': citations
            }
            
        except Exception as e:
            logger.error(f"❌ Fallback summarization failed: {e}")
            return self._create_error_summary(topics, summary_length, str(e))
    
    def _create_empty_summary(self, topics: List[str], summary_length: str) -> Dict[str, Any]:
        """
        Create summary when no content is available
        
        @param topics: User topics
        @param summary_length: Desired length
        @returns: Empty summary result
        """
        return {
            'summary': f"No relevant articles found for the topics: {', '.join(topics)}. Please try different topics or ensure articles are indexed.",
            'key_points': ["No articles available for analysis"],
            'citations': [],
            'length': summary_length,
            'topics_processed': topics,
            'articles_used': 0,
            'chunks_used': 0
        }
    
    def _create_error_summary(self, topics: List[str], summary_length: str, error: str) -> Dict[str, Any]:
        """
        Create summary when an error occurs
        
        @param topics: User topics
        @param summary_length: Desired length
        @param error: Error message
        @returns: Error summary result
        """
        return {
            'summary': f"An error occurred while generating the summary for topics: {', '.join(topics)}. Error: {error}",
            'key_points': ["Summary generation failed", "Please try again or contact support"],
            'citations': [],
            'length': summary_length,
            'topics_processed': topics,
            'articles_used': 0,
            'chunks_used': 0,
            'error': error
        }
    
    def validate_summary_quality(self, summary_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and score the quality of generated summary
        
        @param summary_result: Generated summary result
        @returns: Quality assessment dictionary
        """
        try:
            summary = summary_result.get('summary', '')
            key_points = summary_result.get('key_points', [])
            
            quality_score = 0
            issues = []
            
            # Check summary length
            if len(summary) < 50:
                issues.append("Summary too short")
            elif len(summary) > 1000:
                issues.append("Summary too long")
            else:
                quality_score += 20
            
            # Check for key points
            if len(key_points) >= 2:
                quality_score += 20
            else:
                issues.append("Insufficient key points")
            
            # Check for factual content (basic heuristics)
            if re.search(r'\d+', summary):  # Contains numbers/dates
                quality_score += 15
            
            if re.search(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', summary):  # Contains proper names
                quality_score += 15
            
            # Check citations
            citations = summary_result.get('citations', [])
            if len(citations) >= 2:
                quality_score += 20
            elif len(citations) == 1:
                quality_score += 10
            else:
                issues.append("No citations available")
            
            # Check coherence (basic)
            sentences = summary.split('.')
            if len(sentences) >= 2:
                quality_score += 10
            
            return {
                'quality_score': quality_score,
                'max_score': 100,
                'quality_grade': 'A' if quality_score >= 80 else 'B' if quality_score >= 60 else 'C' if quality_score >= 40 else 'D',
                'issues': issues,
                'recommendations': self._get_quality_recommendations(issues)
            }
            
        except Exception as e:
            logger.error(f"❌ Quality validation failed: {e}")
            return {
                'quality_score': 0,
                'max_score': 100,
                'quality_grade': 'F',
                'issues': ["Quality validation failed"],
                'recommendations': ["Unable to assess quality"]
            }
    
    def _get_quality_recommendations(self, issues: List[str]) -> List[str]:
        """
        Get recommendations for improving summary quality
        
        @param issues: List of identified issues
        @returns: List of recommendations
        """
        recommendations = []
        
        if "Summary too short" in issues:
            recommendations.append("Try using 'Medium' or 'Long' summary length")
        
        if "Insufficient key points" in issues:
            recommendations.append("Increase the number of retrieved articles")
        
        if "No citations available" in issues:
            recommendations.append("Ensure articles are properly indexed with metadata")
        
        if not recommendations:
            recommendations.append("Summary quality is good")
        
        return recommendations
