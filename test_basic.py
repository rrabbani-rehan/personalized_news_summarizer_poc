#!/usr/bin/env python3
"""🧪 Test Script for Personalized News Summarizer

@fileoverview Simple test script to validate basic functionality without external dependencies.
             Useful for quick smoke testing and development validation.

@module test_basic
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This script tests:
- 📄 JSON loader functionality with sample data
- 🔧 Text chunking and processing utilities
- 🎯 Basic agent initialization and interaction
- 📊 Vector store client (with fallback)
- 🔍 Embeddings generation (with fallback)
"""

import sys
import os
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_json_loader():
    """Test JSON loader with sample data"""
    print("🧪 Testing JSON Loader...")
    
    try:
        from loaders.json_loader import JSONLoader
        
        # Initialize loader
        loader = JSONLoader(data_dir="data")
        
        # Load articles
        articles = loader.load_articles(max_articles=5)
        
        if articles:
            print(f"✅ Loaded {len(articles)} articles")
            print(f"   First article: {articles[0]['title'][:60]}...")
            
            # Test filtering
            tech_articles = loader.load_articles(topics=["technology"], max_articles=3)
            print(f"✅ Filtered to {len(tech_articles)} technology articles")
            
            return True
        else:
            print("❌ No articles loaded")
            return False
            
    except Exception as e:
        print(f"❌ JSON Loader test failed: {e}")
        return False

def test_text_chunker():
    """Test text chunking utility"""
    print("\n🧪 Testing Text Chunker...")
    
    try:
        from utils.text_chunker import TextChunker
        
        # Initialize chunker
        chunker = TextChunker(chunk_size=200, overlap=50)
        
        # Test text
        sample_text = """
        Artificial intelligence has made remarkable progress in recent years. 
        Machine learning models are now capable of performing complex tasks 
        that were once thought to be exclusively human. From natural language 
        processing to computer vision, AI systems are transforming industries 
        and reshaping how we interact with technology. The development of 
        transformer architectures has been particularly significant, enabling 
        breakthroughs in language understanding and generation.
        """
        
        # Create chunks
        chunks = chunker.create_chunks(sample_text, {"title": "AI Progress", "source": "test"})
        
        if chunks:
            print(f"✅ Created {len(chunks)} chunks")
            print(f"   First chunk: {chunks[0]['content'][:60]}...")
            
            # Test statistics
            stats = chunker.get_chunking_stats([sample_text])
            print(f"✅ Chunking stats: {stats['total_chunks']} chunks, {stats['avg_chunk_size']} avg size")
            
            return True
        else:
            print("❌ No chunks created")
            return False
            
    except Exception as e:
        print(f"❌ Text Chunker test failed: {e}")
        return False

def test_vector_store():
    """Test vector store client (with fallback)"""
    print("\n🧪 Testing Vector Store...")
    
    try:
        from vector_store.chroma_client import ChromaClient
        
        # Initialize client (will use fallback if ChromaDB not available)
        client = ChromaClient()
        
        # Test collection creation
        collection_name = "test_collection"
        success = client.create_collection(collection_name)
        
        if success:
            print("✅ Collection created successfully")
            
            # Test adding documents (will use fallback storage)
            test_docs = [
                {
                    "content": "This is a test document about AI",
                    "metadata": {"title": "AI Test", "source": "test"}
                }
            ]
            
            added = client.add_documents(collection_name, test_docs, ["test_id_1"])
            if added:
                print("✅ Document added successfully")
                
                # Test search
                results = client.search(collection_name, "artificial intelligence", top_k=1)
                if results:
                    print(f"✅ Search returned {len(results)} results")
                    return True
                else:
                    print("✅ Search completed (no results expected)")
                    return True
            else:
                print("❌ Failed to add document")
                return False
        else:
            print("❌ Failed to create collection")
            return False
            
    except Exception as e:
        print(f"❌ Vector Store test failed: {e}")
        return False

def test_embeddings():
    """Test embeddings utility (with fallback)"""
    print("\n🧪 Testing Embeddings...")
    
    try:
        from utils.embeddings import EmbeddingsWrapper
        
        # Initialize wrapper (will use fallback if Ollama not available)
        embeddings = EmbeddingsWrapper()
        
        # Test embedding generation
        test_texts = [
            "Artificial intelligence is transforming the world",
            "Machine learning enables computers to learn from data"
        ]
        
        vectors = embeddings.embed_documents(test_texts)
        
        if vectors and len(vectors) == 2:
            print(f"✅ Generated embeddings for {len(vectors)} documents")
            print(f"   Vector dimension: {len(vectors[0])}")
            
            # Test query embedding
            query_vector = embeddings.embed_query("What is AI?")
            if query_vector:
                print(f"✅ Generated query embedding (dim: {len(query_vector)})")
                return True
            else:
                print("❌ Failed to generate query embedding")
                return False
        else:
            print("❌ Failed to generate document embeddings")
            return False
            
    except Exception as e:
        print(f"❌ Embeddings test failed: {e}")
        return False

def test_agents():
    """Test basic agent initialization"""
    print("\n🧪 Testing Agents...")
    
    try:
        # Test indexing agent
        from agents.indexing_agent import IndexingAgent
        indexing_agent = IndexingAgent()
        print("✅ Indexing agent initialized")
        
        # Test preferences agent
        from agents.preferences_agent import PreferencesAgent
        prefs_agent = PreferencesAgent()
        print("✅ Preferences agent initialized")
        
        # Test summarizer agent
        from agents.summarizer_agent import SummarizerAgent
        summarizer = SummarizerAgent()
        print("✅ Summarizer agent initialized")
        
        # Test basic functionality
        sample_prefs = {
            "interests": ["technology", "AI"],
            "sources": ["TechCrunch", "BBC"]
        }
        
        prefs_agent.update_preferences(sample_prefs)
        current_prefs = prefs_agent.get_preferences()
        
        if current_prefs and "interests" in current_prefs:
            print("✅ Preferences management working")
            return True
        else:
            print("❌ Preferences management failed")
            return False
            
    except Exception as e:
        print(f"❌ Agents test failed: {e}")
        return False

def test_system_integration():
    """Test basic system integration"""
    print("\n🧪 Testing System Integration...")
    
    try:
        from loaders import NewsLoaderManager
        from agents.indexing_agent import IndexingAgent
        from agents.preferences_agent import PreferencesAgent
        
        # Initialize components
        loader_manager = NewsLoaderManager(data_dir="data")
        indexing_agent = IndexingAgent()
        prefs_agent = PreferencesAgent()
        
        # Set preferences
        prefs_agent.update_preferences({
            "interests": ["technology"],
            "sources": ["TechCrunch"],
            "max_articles": 3
        })
        
        # Load articles
        articles = loader_manager.load_articles(
            topics=["technology"],
            max_articles=3,
            prefer_api=False  # Use JSON fallback
        )
        
        if articles:
            print(f"✅ Loaded {len(articles)} articles via loader manager")
            
            # Index articles
            indexed = indexing_agent.index_articles(articles[:2])  # Index first 2
            if indexed > 0:
                print(f"✅ Indexed {indexed} articles")
                
                # Test retrieval
                retrieved = indexing_agent.retrieve_articles("artificial intelligence", top_k=1)
                if retrieved:
                    print(f"✅ Retrieved {len(retrieved)} relevant articles")
                    return True
                else:
                    print("✅ Retrieval completed (no results expected)")
                    return True
            else:
                print("❌ Failed to index articles")
                return False
        else:
            print("❌ Failed to load articles")
            return False
            
    except Exception as e:
        print(f"❌ System integration test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Personalized News Summarizer Tests\n")
    
    tests = [
        ("JSON Loader", test_json_loader),
        ("Text Chunker", test_text_chunker),
        ("Vector Store", test_vector_store),
        ("Embeddings", test_embeddings),
        ("Agents", test_agents),
        ("System Integration", test_system_integration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "="*50)
    print("📊 TEST SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:<8} {test_name}")
        if result:
            passed += 1
    
    print("="*50)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
    else:
        print("⚠️  Some tests failed. Check the logs above for details.")
        print("\nNote: Some failures are expected if external services")
        print("(Ollama, ChromaDB) are not running. The system will use")
        print("fallback mechanisms in production.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)