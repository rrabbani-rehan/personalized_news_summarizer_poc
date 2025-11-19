# 🏗️ Project Structure

```
personalized_news_summarizer/
├── 📱 Frontend & API
│   ├── app/
│   │   ├── main.py              # Streamlit web interface
│   │   └── api.py               # FastAPI REST endpoints
│   
├── 🤖 Multi-Agent System  
│   ├── agents/
│   │   ├── indexing_agent.py    # Article loading & vector indexing
│   │   ├── preferences_agent.py # User preference management
│   │   └── summarizer_agent.py  # LLM-powered summarization
│   
├── 📰 Data Loading
│   ├── loaders/
│   │   ├── __init__.py          # Loader manager
│   │   ├── news_api_loader.py   # News API integration
│   │   └── json_loader.py       # JSON fallback data
│   
├── 🔍 Vector & Embeddings
│   ├── vector_store/
│   │   └── chroma_client.py     # ChromaDB integration
│   ├── utils/
│   │   ├── embeddings.py        # Ollama embeddings wrapper
│   │   └── text_chunker.py      # Advanced text processing
│   
├── 🐳 Deployment
│   ├── Dockerfile              # Container definition
│   ├── docker-compose.yml      # Multi-service orchestration
│   ├── nginx.conf              # Reverse proxy config
│   ├── .env.example            # Environment template
│   └── .dockerignore           # Docker build exclusions
│   
├── 🧪 Testing & Quality
│   ├── test_basic.py           # Basic functionality tests
│   ├── requirements.txt        # Production dependencies  
│   ├── requirements-dev.txt    # Development dependencies
│   └── .github/workflows/ci.yml # CI/CD pipeline
│   
├── 📚 Documentation
│   ├── README.md               # Complete user guide
│   ├── CONTRIBUTING.md         # Development guidelines
│   ├── LICENSE                 # MIT license
│   └── quick_start.py          # Interactive setup script
│   
└── 📁 Runtime Directories (auto-created)
    ├── data/                   # Persistent data storage
    │   ├── chroma/            # Vector database files
    │   ├── sample_news.json   # Fallback news dataset
    │   └── preferences.json   # User preferences
    └── logs/                   # Application logs
```

## 🎯 Key Features

### 🤖 **Multi-Agent Architecture**
- **Indexing Agent**: News API integration, article processing, vector storage
- **Preferences Agent**: User learning, preference optimization, source boosting  
- **Summarizer Agent**: LLM orchestration, personalized summary generation

### 🔍 **Advanced RAG System**
- **ChromaDB**: High-performance vector database with persistence
- **Ollama Integration**: Local LLM deployment (nomic-embed-text, llama2)
- **Smart Chunking**: Sentence-boundary-aware text processing

### 🌐 **Flexible Data Sources**
- **News API**: Real-time articles from 70+ sources
- **JSON Fallback**: Comprehensive sample dataset for offline use
- **Extensible**: Easy integration of additional news sources

### 🎨 **Production-Ready UI**
- **Streamlit**: Interactive web interface with real-time updates
- **FastAPI**: RESTful API endpoints for programmatic access
- **Responsive Design**: Mobile-friendly interface

### 🐳 **Complete DevOps**
- **Docker**: Full containerization with docker-compose
- **CI/CD**: GitHub Actions with testing and deployment
- **Monitoring**: Health checks and comprehensive logging
- **Security**: Nginx reverse proxy with rate limiting

## 🚀 **Deployment Options**

### Option 1: Docker (Recommended)
```bash
# Quick start with Docker
./quick_start.py --docker

# Or manual Docker deployment
docker-compose up -d
```

### Option 2: Local Development
```bash
# Interactive setup
./quick_start.py --local

# Or manual setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 🧪 **Testing & Validation**
```bash
# Run basic functionality tests
./test_basic.py

# Run with pytest (when available)
pytest tests/

# Performance benchmarking
pytest tests/performance/ --benchmark
```

## 📊 **System Architecture**

```
┌─────────────────┐    ┌─────────────────┐
│  Streamlit UI   │    │    FastAPI      │
│  (Port 8501)    │    │  (Port 8000)    │
└────────┬────────┘    └────────┬────────┘
         │                      │
         └─────────┬─────────────┘
                   │
      ┌────────────┴─────────────┐
      │    Multi-Agent System    │
      │     (LangChain)          │
      └─────┬────────┬─────┬─────┘
            │        │     │
   ┌────────┼────┐   │   ┌─┼──────────┐
   │ Indexing    │   │   │ Summarizer │
   │  Agent      │   │   │   Agent    │
   └─────┬───────┘   │   └─────┬──────┘
         │           │         │
    ┌────┼─────┐     │    ┌────┼─────┐
    │ News     │     │    │ Ollama   │
    │ APIs     │     │    │   LLM    │
    └──────────┘     │    └──────────┘
                     │
           ┌─────────┼─────────┐
           │  Preferences      │
           │     Agent         │
           └─────────┬─────────┘
                     │
           ┌─────────┼─────────┐
           │   ChromaDB        │
           │ Vector Store      │
           └───────────────────┘
```

## 🎯 **Usage Workflow**

1. **Setup**: Run `./quick_start.py` for interactive setup
2. **Configure**: Set preferences and optional News API key  
3. **Launch**: Access web interface at http://localhost:8501
4. **Personalize**: Configure news interests and sources
5. **Summarize**: Enter topic and generate personalized summary
6. **Iterate**: System learns from interactions and improves

## 🔗 **Quick Links**

- 📱 **Web Interface**: http://localhost:8501
- 📚 **API Docs**: http://localhost:8000/docs  
- 🔍 **Health Check**: http://localhost:8501/_stcore/health
- 📊 **ChromaDB**: http://localhost:8002
- 🤖 **Ollama**: http://localhost:11434

---

**Built with ❤️ using modern AI/ML best practices**