"""🎯 Personalized News Summarizer - Streamlit Frontend

@fileoverview Interactive web interface for personalized news summarization with RAG architecture.
             Features topic selection, preference management, and AI-generated summaries with citations.

@module app.main
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
Streamlit application providing:
- 📰 Topic-based news retrieval and indexing
- 🎛️ User preference management (sources, keywords, length)
- 🤖 Multi-agent RAG-based personalized summarization
- 📊 Interactive article display with expandable content
- 💾 Summary export and citation management
- 🔄 Real-time indexing and retrieval controls
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from agents.indexing_agent import IndexingAgent
from agents.preferences_agent import PreferencesAgent
from agents.summarizer_agent import SummarizerAgent
from utils.text_chunker import TextChunker
import json
from datetime import datetime
from typing import List, Dict, Any

# Page configuration
st.set_page_config(
    page_title="📰 Personalized News Summarizer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
}
.agent-section {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    margin: 1rem 0;
}
.summary-box {
    background-color: #e8f4fd;
    padding: 1.5rem;
    border-radius: 0.5rem;
    border-left: 4px solid #1f77b4;
}
.citation-box {
    background-color: #f8f9fa;
    padding: 1rem;
    border-radius: 0.3rem;
    margin-top: 1rem;
}
</style>
""", unsafe_allow_html=True)

def initialize_agents():
    """Initialize all three agents"""
    if 'agents_initialized' not in st.session_state:
        with st.spinner("🤖 Initializing AI agents..."):
            st.session_state.indexing_agent = IndexingAgent()
            st.session_state.preferences_agent = PreferencesAgent()
            st.session_state.summarizer_agent = SummarizerAgent()
            st.session_state.agents_initialized = True

def main():
    """Main Streamlit application"""
    # Header
    st.markdown('<div class="main-header">📰 Personalized News Summarizer</div>', unsafe_allow_html=True)
    st.markdown("*AI-powered news summarization with RAG architecture and multi-agent intelligence*")
    
    # Initialize agents
    initialize_agents()
    
    # Sidebar for preferences
    with st.sidebar:
        st.header("🎛️ User Preferences")
        
        # Summary length
        summary_length = st.select_slider(
            "Summary Length",
            options=["Short", "Medium", "Long"],
            value="Medium",
            help="Short: 3-4 sentences, Medium: 5-6 sentences, Long: 7-8 sentences"
        )
        
        # Number of articles to retrieve
        k_articles = st.slider(
            "Number of Articles to Retrieve",
            min_value=3,
            max_value=15,
            value=8,
            help="How many relevant articles to use for summarization"
        )
        
        # Preferred sources
        preferred_sources = st.multiselect(
            "Preferred News Sources",
            options=["BBC", "CNN", "Reuters", "AP News", "The Guardian", "NPR", "TechCrunch", "Other"],
            default=[],
            help="Boost articles from these sources in results"
        )
        
        # Exclude keywords
        exclude_keywords = st.text_input(
            "Exclude Keywords (comma-separated)",
            placeholder="politics, sports, celebrity",
            help="Filter out articles containing these terms"
        )
        
        st.markdown("---")
        st.subheader("🔧 System Controls")
        
        # Index refresh button
        if st.button("🔄 Index/Refresh Articles", use_container_width=True):
            with st.spinner("📚 Indexing articles into vector store..."):
                try:
                    result = st.session_state.indexing_agent.index_articles()
                    if result['success']:
                        st.success(f"✅ Indexed {result['articles_count']} articles with {result['chunks_count']} chunks")
                    else:
                        st.error(f"❌ Indexing failed: {result['error']}")
                except Exception as e:
                    st.error(f"❌ Error during indexing: {str(e)}")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🔍 Topic Input")
        
        # Topic input
        topics = st.text_area(
            "Enter topics of interest (one per line or comma-separated)",
            placeholder="artificial intelligence\nmachine learning\nclimate change",
            height=100,
            help="Enter topics you want to get personalized news summaries about"
        )
        
        # Summarize button
        if st.button("🤖 Generate Personalized Summary", use_container_width=True, type="primary"):
            if not topics.strip():
                st.warning("⚠️ Please enter at least one topic")
            else:
                # Process topics
                topic_list = [topic.strip() for topic in topics.replace(',', '\n').split('\n') if topic.strip()]
                
                with st.spinner("🧠 AI agents are working..."):
                    try:
                        # Step 1: User Preferences Agent
                        st.write("**Step 1:** 🎯 Processing user preferences...")
                        preferences = {
                            'preferred_sources': preferred_sources,
                            'exclude_keywords': [kw.strip() for kw in exclude_keywords.split(',') if kw.strip()],
                            'summary_length': summary_length
                        }
                        
                        query_config = st.session_state.preferences_agent.get_user_query(
                            topics=topic_list,
                            summary_length=summary_length,
                            preferences=preferences
                        )
                        
                        # Step 2: Article Retrieval
                        st.write("**Step 2:** 📚 Retrieving relevant articles...")
                        retrieved_chunks = st.session_state.indexing_agent.retrieve(
                            query=query_config['query'],
                            k=k_articles
                        )
                        
                        if not retrieved_chunks:
                            st.warning("⚠️ No relevant articles found. Try indexing articles first or use different topics.")
                        else:
                            # Step 3: Summary Generation
                            st.write("**Step 3:** ✨ Generating personalized summary...")
                            summary_result = st.session_state.summarizer_agent.generate_summary(
                                chunks=retrieved_chunks,
                                topics=topic_list,
                                summary_length=summary_length,
                                preferences=preferences
                            )
                            
                            # Display results
                            st.success("✅ Summary generated successfully!")
                            
                            # Store results in session state for display
                            st.session_state.last_summary = summary_result
                            st.session_state.last_chunks = retrieved_chunks
                            
                    except Exception as e:
                        st.error(f"❌ Error generating summary: {str(e)}")
                        st.exception(e)
    
    with col2:
        st.subheader("📊 System Status")
        
        # Display agent status
        if st.session_state.get('agents_initialized'):
            st.success("🤖 All agents initialized")
            
            # Get vector store stats
            try:
                stats = st.session_state.indexing_agent.get_collection_stats()
                st.metric("Indexed Articles", stats.get('total_articles', 0))
                st.metric("Total Chunks", stats.get('total_chunks', 0))
            except:
                st.info("📊 No articles indexed yet")
        else:
            st.warning("⚠️ Agents not initialized")
    
    # Display results if available
    if st.session_state.get('last_summary'):
        st.markdown("---")
        st.subheader("📰 Personalized Summary")
        
        summary_result = st.session_state.last_summary
        retrieved_chunks = st.session_state.last_chunks
        
        # Summary display
        st.markdown(f'<div class="summary-box">', unsafe_allow_html=True)
        st.markdown(f"**Summary ({summary_result.get('length', 'Unknown')} length):**")
        st.write(summary_result.get('summary', 'No summary available'))
        
        # Key points
        if summary_result.get('key_points'):
            st.markdown("**Key Points:**")
            for point in summary_result['key_points']:
                st.markdown(f"• {point}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Citations
        if summary_result.get('citations'):
            st.markdown(f'<div class="citation-box">', unsafe_allow_html=True)
            st.markdown("**Sources Used:**")
            for i, citation in enumerate(summary_result['citations'], 1):
                st.markdown(f"{i}. **{citation.get('title', 'Unknown Title')}** - {citation.get('source', 'Unknown Source')}")
                if citation.get('url'):
                    st.markdown(f"   🔗 [{citation['url']}]({citation['url']})")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Download summary
        summary_text = f"""Personalized News Summary
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Summary:
{summary_result.get('summary', '')}

Key Points:
{chr(10).join([f'• {point}' for point in summary_result.get('key_points', [])])}

Sources:
{chr(10).join([f'{i}. {citation.get("title", "Unknown")} - {citation.get("source", "Unknown")}' for i, citation in enumerate(summary_result.get('citations', []), 1)])}
"""
        
        st.download_button(
            label="💾 Download Summary",
            data=summary_text,
            file_name=f"news_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )
        
        # Retrieved articles section
        st.markdown("---")
        st.subheader("📚 Retrieved Articles")
        
        for i, chunk in enumerate(retrieved_chunks[:10], 1):  # Show max 10
            with st.expander(f"📄 Article {i}: {chunk.get('title', 'Unknown Title')[:60]}..."):
                st.markdown(f"**Source:** {chunk.get('source', 'Unknown')}")
                st.markdown(f"**Published:** {chunk.get('published_date', 'Unknown')}")
                if chunk.get('url'):
                    st.markdown(f"**URL:** [{chunk['url']}]({chunk['url']})")
                st.markdown("**Content:**")
                st.write(chunk.get('content', 'No content available')[:500] + "...")
                st.markdown(f"**Relevance Score:** {chunk.get('score', 0):.3f}")

if __name__ == "__main__":
    main()
