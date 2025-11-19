# 📰 Personalized News Summarizer

A sophisticated RAG-based news summarization system that delivers personalized news summaries using multi-agent architecture, vector search, and local LLMs.

## 🎆 Features

### 🤖 Multi-Agent Architecture
- **Article Indexing Agent**: Fetches, processes, and indexes news articles from multiple sources
- **User Preferences Agent**: Learns and adapts to user preferences for personalized content
- **Summary Generation Agent**: Creates concise, relevant summaries with citations

### 🔍 Advanced RAG System
- **Vector Search**: Semantic similarity search using ChromaDB and embeddings
- **Smart Chunking**: Sentence-boundary-aware text processing
- **Source Attribution**: Full citation tracking and reference management

### 🌐 Multiple Data Sources
- **News API Integration**: Real-time news from 70+ sources
- **JSON Fallback**: Comprehensive sample dataset for offline use
- **Custom Sources**: Support for additional news feeds

### 📊 Interactive Interface
- **Streamlit Web UI**: Beautiful, responsive interface
- **Real-time Updates**: Live agent interaction and progress tracking
- **Preference Management**: Easy customization of news preferences

### 🐳 Production Ready
- **Docker Support**: Complete containerization with docker-compose
- **Health Monitoring**: Comprehensive health checks and monitoring
- **Scalable Architecture**: Microservices-based design

## 🛠️ Tech Stack

- **Python 3.9+**: Core application development
- **LangChain**: Multi-agent orchestration and LLM integration
- **ChromaDB**: Vector database for semantic search
- **Ollama**: Local LLM deployment (nomic-embed-text, llama2)
- **Streamlit**: Interactive web interface
- **FastAPI**: REST API endpoints
- **Docker**: Containerization and deployment
- **Nginx**: Reverse proxy and load balancing

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- 8GB+ RAM (for local LLMs)
- Internet connection (for initial model download)

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/your-repo/personalized-news-summarizer.git
cd personalized-news-summarizer

# Copy environment template
cp .env.example .env

# Edit .env with your News API key (optional)
nano .env
```

### 2. Docker Deployment

```bash
# Start the complete stack
docker-compose up -d

# View logs
docker-compose logs -f

# Check service health
docker-compose ps
```

### 3. Access the Application

- **Web Interface**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **ChromaDB**: http://localhost:8002

### 4. First Run Setup

The system will automatically:
1. Download required Ollama models (may take 5-10 minutes)
2. Initialize ChromaDB collections
3. Load sample news data
4. Start the web interface

## 📚 Manual Installation

### System Requirements

- Python 3.9+
- 4GB+ RAM
- 10GB+ free disk space

### Setup Instructions

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install and start Ollama
# Visit: https://ollama.ai/download
ollama serve

# Pull required models
ollama pull nomic-embed-text
ollama pull llama2

# Start ChromaDB (in separate terminal)
chroma run --host localhost --port 8002

# Run the application
streamlit run app/main.py
```

## 💰 Configuration

### Environment Variables

```bash
# News API (optional)
NEWS_API_KEY=your_api_key_here

# Ollama settings
OLLAMA_HOST=localhost:11434
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
OLLAMA_CHAT_MODEL=llama2

# ChromaDB settings
CHROMA_HOST=localhost
CHROMA_PORT=8002
CHROMA_PERSIST_DIR=./data/chroma

# Application settings
MAX_ARTICLES=100
MAX_SUMMARY_LENGTH=500
```

### News API Setup

1. Visit [NewsAPI.org](https://newsapi.org/)
2. Create free account (30,000 requests/month)
3. Get API key
4. Add to `.env` file or set `NEWS_API_KEY` environment variable

**Note**: The system works without News API using the comprehensive JSON fallback dataset.

## 🗺️ Usage Guide

### Web Interface

1. **Open**: Navigate to http://localhost:8501
2. **Set Preferences**: Configure your news interests and sources
3. **Enter Topic**: Type a topic or leave blank for general news
4. **Generate Summary**: Click "Generate Personalized Summary"
5. **Review Results**: Read summary with citations and source links

### API Usage

```python
import requests

# Get health status
response = requests.get("http://localhost:8000/health")
print(response.json())

# Generate summary
response = requests.post(
    "http://localhost:8000/summarize",
    json={
        "topic": "artificial intelligence",
        "max_articles": 10,
        "preferences": {
            "sources": ["TechCrunch", "BBC"],
            "interests": ["technology", "science"]
        }
    }
)
print(response.json())
```

### Python Integration

```python
from agents.summarizer_agent import SummarizerAgent
from agents.indexing_agent import IndexingAgent
from agents.preferences_agent import PreferencesAgent

# Initialize agents
indexing_agent = IndexingAgent()
prefs_agent = PreferencesAgent()
summarizer = SummarizerAgent()

# Load and index articles
articles = indexing_agent.load_articles(
    topics=["artificial intelligence"],
    max_articles=20
)

# Set user preferences
prefs_agent.update_preferences({
    "interests": ["technology", "AI", "machine learning"],
    "sources": ["TechCrunch", "BBC", "Reuters"]
})

# Generate personalized summary
summary = summarizer.generate_summary(
    topic="AI breakthroughs",
    preferences=prefs_agent.get_preferences()
)

print(summary)
```

## 🔧 Architecture

### System Components

```
┌───────────────┐    ┌───────────────┐
│  Streamlit UI  │    │   FastAPI    │
│  (Port 8501)  │    │  (Port 8000) │
└──────┬──────┘    └──────┬──────┘
       │                    │
       └────────┬────────┘
                │
    ┌─────────┼─────────┐
    │    Multi-Agent     │
    │    Orchestrator    │
    └──────┬──┬──┬──────┘
           │    │    │
    ┌──────┼─┐  ┼  ┌┼───────┐
    │ Indexing │  │  │Summarizer│
    │  Agent   │  │  │  Agent   │
    └────┬────┘  │  └────┬────┘
         │       │       │
    ┌────┼───┐   │  ┌────┼─────┐
    │ News    │   │  │  Ollama  │
    │ APIs    │   │  │   LLM   │
    └─────────┘   │  └─────────┘
                │
        ┌───────┼───────┐
        │  Preferences   │
        │     Agent     │
        └───────┬───────┘
                │
        ┌───────┼───────┐
        │   ChromaDB    │
        │ Vector Store │
        └───────────────┘
```

### Data Flow

1. **Article Ingestion**: News APIs → Article Processing → Vector Storage
2. **User Input**: Topic + Preferences → Query Enhancement → Semantic Search
3. **Summary Generation**: Retrieved Articles → LLM Processing → Personalized Summary
4. **Feedback Loop**: User Interactions → Preference Learning → Improved Results

## 📄 API Documentation

### Endpoints

#### Health Check
```
GET /health
Response: {"status": "healthy", "timestamp": "2024-11-18T10:30:00Z"}
```

#### Index Articles
```
POST /index
Body: {
  "sources": ["BBC", "Reuters"],
  "topics": ["technology"],
  "max_articles": 50
}
```

#### Generate Summary
```
POST /summarize
Body: {
  "topic": "artificial intelligence",
  "max_articles": 10,
  "preferences": {
    "sources": ["TechCrunch"],
    "interests": ["AI", "machine learning"]
  }
}
```

#### Get Status
```
GET /status
Response: {
  "agents": {"indexing": "ready", "preferences": "ready", "summarizer": "ready"},
  "services": {"ollama": "connected", "chroma": "connected"}
}
```

## 🔍 Troubleshooting

### Common Issues

#### "Ollama not responding"
```bash
# Check Ollama status
docker-compose logs ollama

# Restart Ollama
docker-compose restart ollama

# Pull models manually
docker-compose exec ollama ollama pull nomic-embed-text
```

#### "ChromaDB connection failed"
```bash
# Check ChromaDB logs
docker-compose logs chroma

# Reset ChromaDB data
docker-compose down
docker volume rm personalized-news-summarizer_chroma-data
docker-compose up -d
```

#### "News API rate limit exceeded"
- System automatically falls back to JSON data
- Check your API usage at newsapi.org
- Consider upgrading your News API plan

#### "Out of memory errors"
- Increase Docker memory allocation (8GB+ recommended)
- Use smaller LLM models
- Reduce `max_articles` parameter

### Performance Optimization

1. **Memory Usage**:
   - Monitor with `docker stats`
   - Adjust `max_articles` and `max_summary_length`
   - Use model quantization for Ollama

2. **Response Time**:
   - Enable embedding caching
   - Use persistent ChromaDB volumes
   - Pre-index frequently requested topics

3. **Scalability**:
   - Use nginx load balancing
   - Scale with `docker-compose up --scale news-summarizer=3`
   - Implement Redis caching

## 🛡️ Security

### Production Deployment

1. **Environment Security**:
   ```bash
   # Use secrets management
   echo "NEWS_API_KEY=xxx" | docker secret create news_api_key -
   
   # Enable SSL
   cp your-cert.pem ssl/cert.pem
   cp your-key.pem ssl/key.pem
   
   # Start with proxy
   docker-compose --profile proxy up -d
   ```

2. **Network Security**:
   - Use internal Docker networks
   - Enable Nginx rate limiting
   - Configure SSL/TLS certificates
   - Implement authentication middleware

3. **Data Security**:
   - Encrypt persistent volumes
   - Regular security updates
   - Monitor access logs
   - Implement backup strategies

## 🤝 Contributing

### Development Setup

```bash
# Clone repository
git clone https://github.com/your-repo/personalized-news-summarizer.git
cd personalized-news-summarizer

# Create development environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Run tests
pytest tests/

# Start development server
streamlit run app/main.py --server.runOnSave=true
```

### Code Style

- **Formatting**: Black, isort
- **Linting**: Ruff, mypy
- **Testing**: pytest, coverage
- **Documentation**: Google-style docstrings

### Pull Request Process

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🚀 Roadmap

### Version 2.0
- [ ] Multi-language support
- [ ] Advanced personalization with ML
- [ ] Real-time news streaming
- [ ] Mobile app interface
- [ ] Enterprise SSO integration

### Version 1.5
- [ ] Email digest automation
- [ ] PDF export functionality
- [ ] Custom RSS feed support
- [ ] Advanced analytics dashboard
- [ ] Webhook notifications

## ❓ Support

- 📚 **Documentation**: [Wiki](https://github.com/your-repo/wiki)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- 🐛 **Issues**: [Bug Reports](https://github.com/your-repo/issues)
- 📧 **Email**: support@your-domain.com

---

**Made with ❤️ by the Personalized News Summarizer Team**
