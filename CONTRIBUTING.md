# 🤝 Contributing to Personalized News Summarizer

Thank you for your interest in contributing to the Personalized News Summarizer! This document provides guidelines and information for contributors.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)

## 📁 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

### Our Pledge

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- Git
- Docker and Docker Compose (for full development setup)
- Basic knowledge of:
  - Python and async programming
  - LangChain and vector databases
  - Streamlit or FastAPI
  - Docker containerization

### Quick Contribution Setup

```bash
# 1. Fork the repository on GitHub
# 2. Clone your fork
git clone https://github.com/YOUR-USERNAME/personalized-news-summarizer.git
cd personalized-news-summarizer

# 3. Add upstream remote
git remote add upstream https://github.com/ORIGINAL-OWNER/personalized-news-summarizer.git

# 4. Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 5. Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 6. Install pre-commit hooks
pre-commit install

# 7. Create a feature branch
git checkout -b feature/your-feature-name
```

## 🛠️ Development Setup

### Full Development Environment

```bash
# Start development services
docker-compose -f docker-compose.dev.yml up -d

# Or run individual services
ollama serve &
chroma run --host localhost --port 8002 &

# Run the application in development mode
streamlit run app/main.py --server.runOnSave=true
```

### Environment Configuration

```bash
# Copy development environment template
cp .env.example .env.dev

# Edit with your development settings
# Set NEWS_API_KEY for testing with real data
echo "NEWS_API_KEY=your_dev_api_key" >> .env.dev
```

### Testing Setup

```bash
# Run all tests
pytest

# Run tests with coverage
pytest --cov=. --cov-report=html

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
pytest tests/agents/

# Run tests in watch mode
ptw -- --testmon
```

## 📝 Contributing Guidelines

### Types of Contributions

We welcome several types of contributions:

1. **🐛 Bug Fixes**: Fix issues in the codebase
2. **✨ New Features**: Add new functionality
3. **📄 Documentation**: Improve or add documentation
4. **📊 Performance**: Optimize performance
5. **🧪 Tests**: Add or improve test coverage
6. **🔧 Refactoring**: Improve code structure

### Contribution Workflow

1. **Check Issues**: Look for existing issues or create a new one
2. **Discuss**: Comment on the issue to discuss your approach
3. **Fork & Branch**: Create a feature branch from main
4. **Develop**: Write your code following our standards
5. **Test**: Ensure all tests pass and add new tests
6. **Document**: Update documentation as needed
7. **Submit**: Create a pull request

### Branch Naming Convention

```bash
# Feature branches
feature/add-rss-feed-support
feature/implement-user-authentication

# Bug fix branches
bugfix/fix-memory-leak-in-embeddings
bugfix/resolve-docker-compose-issue

# Documentation branches
docs/update-api-documentation
docs/add-deployment-guide

# Performance branches
perf/optimize-vector-search
perf/improve-chunking-algorithm
```

## 🎨 Coding Standards

### Python Code Style

We follow PEP 8 with some modifications:

```python
# Use descriptive variable names
user_preferences = get_user_preferences()
article_embeddings = generate_embeddings(articles)

# Function and method documentation
def generate_summary(articles: List[Dict], preferences: UserPreferences) -> Summary:
    """
    Generate personalized news summary.
    
    @param articles: List of article dictionaries
    @param preferences: User preference configuration
    @returns: Generated summary with citations
    @raises: SummaryGenerationError if LLM fails
    """
    # Implementation here
    pass

# Type hints are required
def process_articles(articles: List[Article]) -> List[ProcessedArticle]:
    return [process_single_article(article) for article in articles]

# Use async/await for I/O operations
async def fetch_news_articles(api_key: str) -> List[Article]:
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}?key={api_key}")
        return parse_articles(response.json())
```

### Code Organization

```
project_root/
├── agents/           # Multi-agent implementations
│   ├── base_agent.py # Base agent class
│   ├── indexing_agent.py
│   ├── preferences_agent.py
│   └── summarizer_agent.py
├── app/              # Application interfaces
│   ├── main.py       # Streamlit UI
│   └── api.py        # FastAPI endpoints
├── loaders/          # Data loading modules
├── utils/            # Utility functions
├── vector_store/     # Vector database clients
├── tests/            # Test suite
│   ├── unit/         # Unit tests
│   ├── integration/  # Integration tests
│   └── fixtures/     # Test data
└── docs/             # Documentation
```

### Error Handling

```python
# Use specific exception types
class NewsAPIError(Exception):
    """Raised when News API calls fail"""
    pass

class EmbeddingGenerationError(Exception):
    """Raised when embedding generation fails"""
    pass

# Implement graceful fallbacks
def get_articles_with_fallback(api_key: Optional[str]) -> List[Article]:
    try:
        if api_key:
            return fetch_from_api(api_key)
    except NewsAPIError as e:
        logger.warning(f"API failed, using JSON fallback: {e}")
    
    return load_from_json()

# Log errors appropriately
logger.error(f"Failed to process article {article_id}: {str(e)}", exc_info=True)
```

### Configuration Management

```python
# Use Pydantic for configuration
from pydantic import BaseSettings

class Settings(BaseSettings):
    news_api_key: Optional[str] = None
    ollama_host: str = "localhost:11434"
    chroma_host: str = "localhost"
    chroma_port: int = 8002
    max_articles: int = 100
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## 🧪 Testing Guidelines

### Test Structure

```python
# test_summarizer_agent.py
import pytest
from unittest.mock import Mock, patch
from agents.summarizer_agent import SummarizerAgent

class TestSummarizerAgent:
    @pytest.fixture
    def summarizer_agent(self):
        return SummarizerAgent()
    
    @pytest.fixture
    def sample_articles(self):
        return [
            {
                "title": "AI Breakthrough",
                "content": "Researchers achieve...",
                "source": "TechCrunch"
            }
        ]
    
    def test_generate_summary_success(self, summarizer_agent, sample_articles):
        """Test successful summary generation"""
        # Arrange
        topic = "artificial intelligence"
        
        # Act
        summary = summarizer_agent.generate_summary(topic, sample_articles)
        
        # Assert
        assert summary is not None
        assert len(summary.content) > 0
        assert len(summary.citations) > 0
    
    @patch('agents.summarizer_agent.OllamaClient')
    def test_generate_summary_ollama_failure(self, mock_ollama, summarizer_agent):
        """Test graceful handling of Ollama failures"""
        # Arrange
        mock_ollama.return_value.generate.side_effect = Exception("Ollama down")
        
        # Act & Assert
        with pytest.raises(SummaryGenerationError):
            summarizer_agent.generate_summary("topic", [])
    
    @pytest.mark.asyncio
    async def test_async_summary_generation(self, summarizer_agent):
        """Test asynchronous summary generation"""
        # Implementation for async tests
        pass
    
    @pytest.mark.integration
    def test_end_to_end_summary(self, summarizer_agent):
        """Integration test with real services"""
        # Requires running services
        pass
```

### Test Categories

```bash
# Unit tests (fast, isolated)
pytest tests/unit/ -v

# Integration tests (slower, requires services)
pytest tests/integration/ -v --integration

# End-to-end tests (full system)
pytest tests/e2e/ -v --e2e

# Performance tests
pytest tests/performance/ -v --benchmark
```

## 📚 Documentation

### Docstring Format

We use Google-style docstrings:

```python
def complex_function(param1: str, param2: Optional[List[int]] = None) -> Dict[str, Any]:
    """
    Brief description of the function.
    
    Longer description explaining the function's purpose,
    behavior, and any important implementation details.
    
    Args:
        param1: Description of the first parameter
        param2: Description of the optional second parameter.
               Defaults to None.
    
    Returns:
        Dictionary containing the results with keys:
        - 'status': Operation status string
        - 'data': Processed data object
        - 'metadata': Additional information
    
    Raises:
        ValueError: If param1 is empty or invalid
        ProcessingError: If data processing fails
    
    Example:
        >>> result = complex_function("test", [1, 2, 3])
        >>> print(result['status'])
        'success'
    
    Note:
        This function is thread-safe but not recommended
        for concurrent use with shared resources.
    """
```

### README Updates

When adding features, update:

- Feature list in README.md
- Usage examples
- Configuration options
- API documentation
- Troubleshooting section

## 🔄 Pull Request Process

### Before Submitting

1. **Sync with upstream**:
   ```bash
   git fetch upstream
   git checkout main
   git merge upstream/main
   git checkout your-feature-branch
   git rebase main
   ```

2. **Run quality checks**:
   ```bash
   # Format code
   black .
   isort .
   
   # Lint code
   ruff check .
   mypy .
   
   # Run tests
   pytest --cov=. --cov-report=term-missing
   
   # Security check
   bandit -r . -x tests/
   ```

3. **Update documentation**:
   - Add docstrings to new functions
   - Update README if needed
   - Add changelog entry

### Pull Request Template

```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Added tests for new functionality
- [ ] Manual testing completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Code is commented, particularly in hard-to-understand areas
- [ ] Documentation updated
- [ ] No new warnings introduced

## Screenshots (if applicable)
[Add screenshots of UI changes]

## Additional Notes
[Any additional information or context]
```

### Review Process

1. **Automated Checks**: CI/CD pipeline runs automatically
2. **Code Review**: At least one maintainer reviews the code
3. **Testing**: Reviewers may test the changes locally
4. **Approval**: Changes must be approved before merging
5. **Merge**: Maintainers will merge approved PRs

## 🐛 Issue Reporting

### Bug Reports

Use the bug report template:

```markdown
**Bug Description**
Clear description of the bug.

**Steps to Reproduce**
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected Behavior**
What you expected to happen.

**Screenshots**
If applicable, add screenshots.

**Environment:**
- OS: [e.g. macOS 12.0]
- Python version: [e.g. 3.9.7]
- Docker version: [if applicable]
- Browser: [if web-related]

**Additional Context**
Any other context about the problem.
```

### Feature Requests

```markdown
**Is your feature request related to a problem?**
Clear description of the problem.

**Describe the solution you'd like**
Clear description of what you want to happen.

**Describe alternatives you've considered**
Other solutions or features you've considered.

**Additional context**
Screenshots, mockups, or examples.
```

## 💬 Communication

### Getting Help

- **GitHub Discussions**: For questions and general discussion
- **Issues**: For bug reports and feature requests
- **Discord/Slack**: For real-time community chat (if available)
- **Email**: For security issues or sensitive topics

### Response Times

- **Bug Reports**: Within 48 hours
- **Feature Requests**: Within 1 week
- **Pull Requests**: Within 3-5 days
- **Security Issues**: Within 24 hours

## 🎆 Recognition

Contributors are recognized in:

- README.md contributors section
- Release notes for significant contributions
- Annual contributor spotlight
- Conference talk acknowledgments

## 📚 Resources

### Learning Resources

- [LangChain Documentation](https://python.langchain.com/docs/get_started/introduction)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Ollama Documentation](https://ollama.ai/docs)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

### Project Resources

- [Architecture Decision Records](docs/adr/)
- [API Documentation](docs/api/)
- [Deployment Guide](docs/deployment/)
- [Performance Benchmarks](docs/performance/)

Thank you for contributing to the Personalized News Summarizer! 🚀
