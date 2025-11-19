"""📄 JSON News Loader

@fileoverview Fallback news loader that reads articles from JSON files when external APIs
             are unavailable, providing consistent data format and comprehensive sample data.

@module loaders.json_loader
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This module provides:
- 📄 JSON file-based news article loading
- 🔄 Fallback data source when APIs are unavailable
- 📋 Comprehensive sample news dataset
- 🔍 Data validation and normalization
- 🎛️ Configurable data sources and filtering
"""

import logging
from typing import List, Dict, Any, Optional
import json
from pathlib import Path
from datetime import datetime, timedelta
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JSONLoader:
    """
    JSON News Loader
    
    @description Loads news articles from JSON files, providing a reliable fallback
                data source with comprehensive sample news data.
    
    @class JSONLoader
    @memberof loaders
    @since 1.0.0
    @version 1.0.0
    
    @example
    ```python
    # Initialize loader
    loader = JSONLoader(data_dir="./data")
    
    # Load articles with filtering
    articles = loader.load_articles(
        sources=["TechCrunch"],
        topics=["technology"],
        max_articles=10
    )
    
    # Add custom articles
    success = loader.add_custom_articles(
        articles=[{"title": "Custom Article", "content": "..."}],
        filename="custom.json"
    )
    ```
    
    @see {@link NewsAPILoader} For API-based loading
    @see {@link NewsLoaderManager} For coordinated loading
    """
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize JSON loader
        
        @constructor
        @memberof JSONLoader
        @since 1.0.0
        
        @param {string} data_dir - Directory containing JSON data files (default: "data")
        
        @throws {PermissionError} When data directory cannot be created
        @throws {OSError} When file system operations fail
        
        @example
        ```python
        # Default data directory
        loader = JSONLoader()
        
        # Custom data directory
        loader = JSONLoader(data_dir="/custom/data/path")
        ```
        
        @see {@link JSONLoader.load_articles} For loading operations
        @see {@link JSONLoader.validate_data_integrity} For data validation
        """
        self.data_dir = Path(data_dir)
        self.sample_news_file = self.data_dir / "sample_news.json"
        
        # Ensure data directory exists
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Create sample data if it doesn't exist
        if not self.sample_news_file.exists():
            self._create_sample_data()
        
        logger.info(f"JSON loader initialized with data dir: {data_dir}")
    
    def load_articles(self, sources: Optional[List[str]] = None,
                     topics: Optional[List[str]] = None,
                     max_articles: int = 50) -> List[Dict[str, Any]]:
        """
        Load articles from JSON files
        
        @param sources: Optional source filter
        @param topics: Optional topic filter
        @param max_articles: Maximum number of articles to return
        @returns: List of article dictionaries
        """
        try:
            articles = []
            
            # Load from sample news file
            if self.sample_news_file.exists():
                with open(self.sample_news_file, 'r', encoding='utf-8') as f:
                    sample_articles = json.load(f)
                    articles.extend(sample_articles)
            
            # Load from any additional JSON files in data directory
            for json_file in self.data_dir.glob('*.json'):
                if json_file.name != 'sample_news.json':
                    try:
                        with open(json_file, 'r', encoding='utf-8') as f:
                            additional_articles = json.load(f)
                            if isinstance(additional_articles, list):
                                articles.extend(additional_articles)
                    except Exception as e:
                        logger.warning(f"⚠️ Failed to load {json_file.name}: {e}")
            
            # Apply filters
            filtered_articles = self._apply_filters(articles, sources, topics)
            
            # Limit results
            if len(filtered_articles) > max_articles:
                # Randomly sample to provide variety
                filtered_articles = random.sample(filtered_articles, max_articles)
            
            # Normalize and validate
            normalized_articles = self._normalize_articles(filtered_articles)
            
            logger.info(f"✅ Loaded {len(normalized_articles)} articles from JSON")
            return normalized_articles
            
        except Exception as e:
            logger.error(f"❌ JSON loading failed: {e}")
            return []
    
    def _apply_filters(self, articles: List[Dict[str, Any]], 
                      sources: Optional[List[str]], 
                      topics: Optional[List[str]]) -> List[Dict[str, Any]]:
        """
        Apply source and topic filters to articles
        
        @param articles: List of articles to filter
        @param sources: Optional source filter
        @param topics: Optional topic filter
        @returns: Filtered articles
        """
        filtered_articles = articles
        
        # Apply source filter
        if sources:
            filtered_articles = [
                article for article in filtered_articles
                if any(source.lower() in article.get('source', '').lower() for source in sources)
            ]
        
        # Apply topic filter
        if topics:
            topic_filtered = []
            for article in filtered_articles:
                article_text = (article.get('title', '') + ' ' + 
                              article.get('content', '') + ' ' + 
                              article.get('description', '')).lower()
                
                for topic in topics:
                    if topic.lower() in article_text:
                        topic_filtered.append(article)
                        break
            
            filtered_articles = topic_filtered
        
        return filtered_articles
    
    def _normalize_articles(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Normalize articles to consistent format
        
        @param articles: Raw articles
        @returns: Normalized articles
        """
        normalized = []
        
        for article in articles:
            try:
                # Validate required fields
                if not article.get('title') or not article.get('content'):
                    continue
                
                # Ensure all required fields exist
                normalized_article = {
                    'title': article.get('title', '').strip(),
                    'content': article.get('content', '').strip(),
                    'description': article.get('description', '').strip(),
                    'url': article.get('url', ''),
                    'source': article.get('source', 'Unknown Source'),
                    'author': article.get('author', ''),
                    'published_date': article.get('published_date', ''),
                    'category': article.get('category', 'general'),
                    'image_url': article.get('image_url', ''),
                    'source_type': 'json_file'
                }
                
                # Validate content length
                if len(normalized_article['content']) >= 100:
                    normalized.append(normalized_article)
                    
            except Exception as e:
                logger.warning(f"⚠️ Failed to normalize article: {e}")
                continue
        
        return normalized
    
    def _create_sample_data(self):
        """
        Create comprehensive sample news data
        """
        try:
            # Generate diverse sample articles
            sample_articles = [
                {
                    "title": "Breakthrough in Artificial Intelligence: New Model Achieves Human-Level Performance",
                    "content": "Researchers at leading AI institutes have announced a significant breakthrough in artificial intelligence, with their latest model achieving human-level performance across multiple cognitive tasks. The new system, built on advanced transformer architecture, demonstrates unprecedented capabilities in natural language understanding, reasoning, and problem-solving. This development marks a crucial milestone in the journey toward artificial general intelligence. The model has been tested on various benchmarks, including complex mathematical problems, creative writing tasks, and logical reasoning challenges. Industry experts believe this advancement could revolutionize fields ranging from healthcare and education to scientific research and automation. However, researchers emphasize the importance of responsible development and deployment, highlighting the need for robust safety measures and ethical guidelines. The team plans to release their findings in a peer-reviewed journal and collaborate with the broader AI community to ensure these powerful capabilities benefit humanity as a whole.",
                    "description": "New AI model achieves human-level performance across multiple cognitive tasks, marking a significant milestone in artificial intelligence research.",
                    "url": "https://example-tech-news.com/ai-breakthrough-2024",
                    "source": "TechCrunch",
                    "author": "Dr. Sarah Johnson",
                    "published_date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "technology",
                    "image_url": "https://example.com/ai-breakthrough.jpg"
                },
                {
                    "title": "Climate Change: Global Carbon Emissions Reach New Record High Despite International Efforts",
                    "content": "Global carbon dioxide emissions have reached a new record high this year, despite increasing international efforts to combat climate change. According to the latest report from the International Energy Agency, emissions rose by 1.2% compared to the previous year, driven primarily by increased industrial activity and transportation in developing economies. The findings underscore the urgent need for more aggressive climate action and faster adoption of renewable energy technologies. Scientists warn that current emission levels are inconsistent with limiting global warming to 1.5 degrees Celsius above pre-industrial levels, as outlined in the Paris Agreement. Several factors contributed to this increase, including post-pandemic economic recovery, extreme weather events that increased energy demand for cooling and heating, and delays in clean energy infrastructure deployment. Environmental organizations are calling for immediate policy interventions, including carbon pricing mechanisms, renewable energy incentives, and stricter regulations on fossil fuel industries. The report also highlights positive developments, such as record growth in solar and wind energy installations, which offer hope for future emission reductions if deployment accelerates significantly.",
                    "description": "Despite international climate efforts, global CO2 emissions reach record levels, emphasizing urgent need for accelerated climate action.",
                    "url": "https://example-environmental-news.com/carbon-emissions-record",
                    "source": "Reuters",
                    "author": "Michael Chen",
                    "published_date": (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "environment",
                    "image_url": "https://example.com/climate-change.jpg"
                },
                {
                    "title": "Healthcare Revolution: Gene Therapy Shows Promise for Treating Rare Diseases",
                    "content": "A groundbreaking gene therapy treatment has shown remarkable success in clinical trials for treating rare genetic disorders, offering hope to millions of patients worldwide. The innovative therapy, developed through a collaboration between major pharmaceutical companies and academic research institutions, uses advanced gene editing techniques to correct defective genes at their source. Initial results from Phase III trials demonstrate significant improvement in patient outcomes, with 85% of participants showing measurable benefits and minimal side effects. The treatment targets a group of rare diseases that affect fewer than 200,000 people in the United States but have devastating impacts on patients and families. By directly modifying the genetic code responsible for these conditions, the therapy addresses the root cause rather than just managing symptoms. Regulatory authorities are fast-tracking the approval process given the therapy's potential to transform treatment for these previously untreatable conditions. Healthcare economists estimate that while the initial cost may be high, the long-term benefits could reduce overall healthcare expenses by eliminating the need for lifelong supportive care. Patient advocacy groups are cautiously optimistic, emphasizing the importance of ensuring broad access to these life-changing treatments.",
                    "description": "Revolutionary gene therapy shows unprecedented success in clinical trials, offering new hope for rare disease patients.",
                    "url": "https://example-health-news.com/gene-therapy-breakthrough",
                    "source": "NPR",
                    "author": "Dr. Emily Rodriguez",
                    "published_date": (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "health",
                    "image_url": "https://example.com/gene-therapy.jpg"
                },
                {
                    "title": "Economic Outlook: Global Markets Show Resilience Amid Uncertainty",
                    "content": "Global financial markets demonstrated remarkable resilience this quarter, posting gains despite ongoing geopolitical tensions and economic uncertainties. Major stock indices across the United States, Europe, and Asia recorded positive growth, driven by strong corporate earnings and investor confidence in technological innovation. The technology sector led the rally, with companies specializing in artificial intelligence, renewable energy, and biotechnology attracting significant investment. Economic analysts point to several factors contributing to market stability, including central bank policies that have successfully managed inflation concerns while supporting economic growth. Consumer spending remains robust in key markets, supported by low unemployment rates and wage growth in many developed economies. However, experts caution that several risks remain on the horizon, including potential supply chain disruptions, evolving trade relationships between major economies, and the ongoing transition to sustainable energy systems. Emerging markets showed mixed performance, with some countries benefiting from increased commodity prices while others faced challenges from currency fluctuations. Financial advisors recommend maintaining diversified portfolios and focusing on long-term investment strategies rather than short-term market movements.",
                    "description": "Global markets show resilience with positive growth driven by strong corporate earnings and technological innovation investments.",
                    "url": "https://example-business-news.com/market-resilience-2024",
                    "source": "BBC",
                    "author": "Robert Kim",
                    "published_date": (datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "business",
                    "image_url": "https://example.com/global-markets.jpg"
                },
                {
                    "title": "Space Exploration: International Mission Successfully Lands on Mars",
                    "content": "An international space mission has achieved a historic milestone with the successful landing of an advanced rover on Mars, marking humanity's most ambitious exploration of the Red Planet to date. The mission, a collaboration between multiple space agencies, deployed cutting-edge scientific instruments designed to search for signs of past or present life and analyze the planet's geology and atmosphere. The rover, equipped with state-of-the-art drilling capabilities and analytical tools, has already begun transmitting high-resolution images and preliminary data back to Earth. Scientists are particularly excited about the mission's landing site, chosen for its geological diversity and potential to preserve evidence of ancient microbial life. The rover's advanced AI systems enable it to operate semi-autonomously, making real-time decisions about which areas to explore and samples to collect. This technological achievement represents a significant advancement in robotic exploration capabilities and paves the way for future human missions to Mars. The mission also includes an orbiting component that will serve as a communication relay and conduct its own atmospheric studies. Initial findings have already provided new insights into Mars' climate history and the processes that shaped its surface over billions of years.",
                    "description": "International Mars mission achieves historic success with advanced rover landing, beginning search for signs of life on the Red Planet.",
                    "url": "https://example-space-news.com/mars-mission-success",
                    "source": "The Guardian",
                    "author": "Dr. Lisa Thompson",
                    "published_date": (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "science",
                    "image_url": "https://example.com/mars-rover.jpg"
                },
                {
                    "title": "Education Technology: AI-Powered Learning Platforms Transform Classroom Experience",
                    "content": "Educational institutions worldwide are embracing artificial intelligence-powered learning platforms that are revolutionizing the traditional classroom experience and personalizing education for millions of students. These advanced systems use machine learning algorithms to adapt to individual learning styles, pace, and preferences, creating customized educational pathways that maximize student engagement and achievement. Recent studies show that students using AI-enhanced learning platforms demonstrate 30% better retention rates and show significant improvements in problem-solving skills compared to traditional teaching methods. The technology analyzes student performance in real-time, identifying areas where additional support is needed and automatically adjusting content difficulty and presentation style. Teachers report that these platforms free them from routine administrative tasks, allowing more time for direct student interaction and creative curriculum development. The systems also provide detailed analytics that help educators track progress and identify trends across different student populations. However, implementation challenges remain, including ensuring equitable access to technology and addressing concerns about data privacy and security. Education policymakers are working to establish guidelines that maximize the benefits of AI in education while protecting student rights and maintaining the human elements that are essential to effective teaching and learning.",
                    "description": "AI-powered learning platforms are transforming education by personalizing learning experiences and improving student outcomes globally.",
                    "url": "https://example-education-news.com/ai-learning-platforms",
                    "source": "CNN",
                    "author": "Jennifer Walsh",
                    "published_date": (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "education",
                    "image_url": "https://example.com/ai-education.jpg"
                },
                {
                    "title": "Cybersecurity Alert: New Protection Measures Combat Rising Online Threats",
                    "content": "Cybersecurity experts have developed innovative protection measures to combat the surge in sophisticated online threats that have targeted both individual users and major organizations throughout the year. The new security framework combines artificial intelligence-driven threat detection with advanced encryption protocols to provide comprehensive protection against evolving cyber attacks. Recent data shows a 40% increase in attempted cyber intrusions compared to the previous year, with attackers using increasingly sophisticated techniques including deepfake technology and AI-generated phishing campaigns. The enhanced security measures include real-time threat analysis, behavioral pattern recognition, and automated response systems that can neutralize threats before they cause damage. Major technology companies are collaborating with government agencies and cybersecurity firms to implement these solutions across critical infrastructure and consumer applications. The initiative also includes comprehensive user education programs designed to help individuals recognize and avoid common cyber threats such as social engineering attacks and malicious software. Industry analysts emphasize that cybersecurity is becoming increasingly important as digital transformation accelerates across all sectors of the economy. The new measures are expected to significantly reduce successful cyber attacks and minimize the economic impact of cybercrime on businesses and consumers.",
                    "description": "Advanced cybersecurity measures combining AI and encryption are being deployed to combat rising online threats and cyber attacks.",
                    "url": "https://example-security-news.com/cybersecurity-measures-2024",
                    "source": "AP News",
                    "author": "David Martinez",
                    "published_date": (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "technology",
                    "image_url": "https://example.com/cybersecurity.jpg"
                },
                {
                    "title": "Renewable Energy: Solar Power Costs Drop to Historic Lows",
                    "content": "Solar power costs have dropped to historic lows, making renewable energy more accessible and economically viable than ever before, according to the latest industry analysis. The dramatic cost reduction, primarily driven by technological improvements and economies of scale, has made solar power the cheapest source of electricity in many regions worldwide. Manufacturing innovations in photovoltaic cells, combined with improved installation techniques and grid integration technologies, have contributed to a 70% decrease in solar power costs over the past decade. This price reduction is accelerating adoption rates among both residential and commercial users, with many countries reporting record-breaking installations of new solar capacity. Utility companies are increasingly investing in large-scale solar projects as they become more profitable than traditional fossil fuel alternatives. The trend is also driving job creation in the renewable energy sector, with millions of new positions in manufacturing, installation, and maintenance. Environmental benefits are equally significant, as widespread solar adoption is contributing to substantial reductions in carbon emissions and air pollution. Experts predict that continued technological advancement and supportive government policies will make renewable energy the dominant power source globally within the next two decades, fundamentally transforming how societies generate and consume electricity.",
                    "description": "Solar power costs reach historic lows, accelerating renewable energy adoption and making clean electricity more accessible worldwide.",
                    "url": "https://example-energy-news.com/solar-costs-drop",
                    "source": "Reuters",
                    "author": "Amanda Foster",
                    "published_date": (datetime.now() - timedelta(days=8)).strftime('%Y-%m-%d %H:%M:%S'),
                    "category": "environment",
                    "image_url": "https://example.com/solar-panels.jpg"
                }
            ]
            
            # Save sample data to file
            with open(self.sample_news_file, 'w', encoding='utf-8') as f:
                json.dump(sample_articles, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Created sample news data with {len(sample_articles)} articles")
            
        except Exception as e:
            logger.error(f"❌ Failed to create sample data: {e}")
    
    def add_custom_articles(self, articles: List[Dict[str, Any]], 
                           filename: str = "custom_news.json") -> bool:
        """
        Add custom articles to the JSON data store
        
        @param articles: List of articles to add
        @param filename: Name of the JSON file to create/update
        @returns: True if successful, False otherwise
        """
        try:
            custom_file = self.data_dir / filename
            
            # Load existing articles if file exists
            existing_articles = []
            if custom_file.exists():
                with open(custom_file, 'r', encoding='utf-8') as f:
                    existing_articles = json.load(f)
            
            # Add new articles
            existing_articles.extend(articles)
            
            # Save updated articles
            with open(custom_file, 'w', encoding='utf-8') as f:
                json.dump(existing_articles, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Added {len(articles)} articles to {filename}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to add custom articles: {e}")
            return False
    
    def get_available_categories(self) -> List[str]:
        """
        Get list of available article categories
        
        @returns: List of unique categories
        """
        try:
            articles = self.load_articles()
            categories = set(article.get('category', 'general') for article in articles)
            return sorted(list(categories))
        except Exception as e:
            logger.error(f"❌ Failed to get categories: {e}")
            return ['general', 'technology', 'science', 'health', 'business']
    
    def get_available_sources(self) -> List[str]:
        """
        Get list of available news sources
        
        @returns: List of unique sources
        """
        try:
            articles = self.load_articles()
            sources = set(article.get('source', 'Unknown') for article in articles)
            return sorted(list(sources))
        except Exception as e:
            logger.error(f"❌ Failed to get sources: {e}")
            return ['BBC', 'CNN', 'Reuters', 'TechCrunch', 'NPR']
    
    def get_loader_stats(self) -> Dict[str, Any]:
        """
        Get loader statistics
        
        @returns: Statistics dictionary
        """
        try:
            articles = self.load_articles()
            return {
                'total_articles': len(articles),
                'data_directory': str(self.data_dir),
                'sample_file_exists': self.sample_news_file.exists(),
                'available_sources': len(self.get_available_sources()),
                'available_categories': len(self.get_available_categories()),
                'data_files': len(list(self.data_dir.glob('*.json')))
            }
        except Exception as e:
            logger.error(f"❌ Failed to get stats: {e}")
            return {'total_articles': 0, 'error': str(e)}
    
    def validate_data_integrity(self) -> Dict[str, Any]:
        """
        Validate integrity of stored JSON data
        
        @returns: Validation report
        """
        report = {
            'valid_files': 0,
            'invalid_files': 0,
            'total_articles': 0,
            'validation_errors': []
        }
        
        try:
            for json_file in self.data_dir.glob('*.json'):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                    if isinstance(data, list):
                        report['valid_files'] += 1
                        report['total_articles'] += len(data)
                        
                        # Validate article structure
                        for i, article in enumerate(data):
                            if not isinstance(article, dict):
                                report['validation_errors'].append(
                                    f"{json_file.name}: Article {i} is not a dictionary"
                                )
                            elif not all(key in article for key in ['title', 'content']):
                                report['validation_errors'].append(
                                    f"{json_file.name}: Article {i} missing required fields"
                                )
                    else:
                        report['invalid_files'] += 1
                        report['validation_errors'].append(
                            f"{json_file.name}: Root element is not a list"
                        )
                        
                except json.JSONDecodeError as e:
                    report['invalid_files'] += 1
                    report['validation_errors'].append(
                        f"{json_file.name}: Invalid JSON - {str(e)}"
                    )
                except Exception as e:
                    report['invalid_files'] += 1
                    report['validation_errors'].append(
                        f"{json_file.name}: Read error - {str(e)}"
                    )
            
            report['is_valid'] = len(report['validation_errors']) == 0
            
        except Exception as e:
            report['validation_errors'].append(f"Validation process failed: {str(e)}")
            report['is_valid'] = False
        
        return report
