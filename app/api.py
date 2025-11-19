"""🚀 Personalized News Summarizer - FastAPI Wrapper

@fileoverview Optional FastAPI wrapper providing REST API endpoints for programmatic access
             to the news summarization system with multi-agent RAG architecture.

@module app.api
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from agents.indexing_agent import IndexingAgent
from agents.preferences_agent import PreferencesAgent
from agents.summarizer_agent import SummarizerAgent

# Initialize FastAPI app
app = FastAPI(
    title="Personalized News Summarizer API",
    description="RAG-based news summarization with multi-agent architecture",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
indexing_agent = IndexingAgent()
preferences_agent = PreferencesAgent()
summarizer_agent = SummarizerAgent()

# Pydantic models
class SummarizeRequest(BaseModel):
    topics: List[str] = Field(..., description="List of topics to summarize")
    summary_length: str = Field(default="Medium", description="Summary length: Short, Medium, or Long")
    k_articles: int = Field(default=8, description="Number of articles to retrieve")
    preferred_sources: Optional[List[str]] = Field(default=None, description="Preferred news sources")
    exclude_keywords: Optional[List[str]] = Field(default=None, description="Keywords to exclude")

class SummarizeResponse(BaseModel):
    summary: str
    key_points: List[str]
    citations: List[Dict[str, Any]]
    length: str
    topics_processed: List[str]
    articles_used: int

class IndexResponse(BaseModel):
    success: bool
    articles_count: int
    chunks_count: int
    message: str
    error: Optional[str] = None

class StatusResponse(BaseModel):
    status: str
    agents_initialized: bool
    vector_store_stats: Dict[str, Any]
    timestamp: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Personalized News Summarizer"}

@app.post("/index", response_model=IndexResponse)
async def index_articles():
    """Trigger article indexing"""
    try:
        result = indexing_agent.index_articles()
        return IndexResponse(
            success=result['success'],
            articles_count=result.get('articles_count', 0),
            chunks_count=result.get('chunks_count', 0),
            message=result.get('message', 'Indexing completed'),
            error=result.get('error')
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Indexing failed: {str(e)}"
        )

@app.post("/summarize", response_model=SummarizeResponse)
async def summarize_news(request: SummarizeRequest):
    """Generate personalized news summary"""
    try:
        # Process preferences
        preferences = {
            'preferred_sources': request.preferred_sources or [],
            'exclude_keywords': request.exclude_keywords or [],
            'summary_length': request.summary_length
        }
        
        # Get user query configuration
        query_config = preferences_agent.get_user_query(
            topics=request.topics,
            summary_length=request.summary_length,
            preferences=preferences
        )
        
        # Retrieve relevant articles
        retrieved_chunks = indexing_agent.retrieve(
            query=query_config['query'],
            k=request.k_articles
        )
        
        if not retrieved_chunks:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No relevant articles found for the given topics"
            )
        
        # Generate summary
        summary_result = summarizer_agent.generate_summary(
            chunks=retrieved_chunks,
            topics=request.topics,
            summary_length=request.summary_length,
            preferences=preferences
        )
        
        return SummarizeResponse(
            summary=summary_result.get('summary', ''),
            key_points=summary_result.get('key_points', []),
            citations=summary_result.get('citations', []),
            length=request.summary_length,
            topics_processed=request.topics,
            articles_used=len(retrieved_chunks)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Summarization failed: {str(e)}"
        )

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get system status"""
    try:
        # Get vector store statistics
        stats = indexing_agent.get_collection_stats()
        
        from datetime import datetime
        return StatusResponse(
            status="operational",
            agents_initialized=True,
            vector_store_stats=stats,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Status check failed: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
