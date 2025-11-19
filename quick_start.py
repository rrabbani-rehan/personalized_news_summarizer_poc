#!/usr/bin/env python3
"""🚀 Quick Start Script for Personalized News Summarizer

@fileoverview Interactive setup and launch script that guides users through
             system initialization and provides multiple deployment options.

@module quick_start
@version 1.0.0 
@author Personalized News Summarizer Team
@created 2024-11-18
@since 2024-11-18

@description
This script provides:
- 🎯 Interactive system setup and configuration
- 🐳 Docker deployment with automatic service management
- 💻 Local development environment setup
- 🧪 Health checks and service validation
- 📋 Comprehensive status reporting
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional
import argparse

def print_banner():
    """Print welcome banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     📰 PERSONALIZED NEWS SUMMARIZER                          ║
║                                                              ║
║     🤖 Multi-Agent RAG System for Personalized News         ║
║     🎯 Powered by LangChain + ChromaDB + Ollama            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_requirements() -> Dict[str, bool]:
    """Check system requirements"""
    print("🔍 Checking system requirements...\n")
    
    requirements = {}
    
    # Check Python version
    python_version = sys.version_info
    requirements['python'] = python_version >= (3, 9)
    status = "✅" if requirements['python'] else "❌"
    print(f"{status} Python 3.9+: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Check Docker
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True, timeout=5)
        requirements['docker'] = result.returncode == 0
        version = result.stdout.strip() if result.returncode == 0 else "Not found"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        requirements['docker'] = False
        version = "Not found"
    
    status = "✅" if requirements['docker'] else "❌"
    print(f"{status} Docker: {version}")
    
    # Check Docker Compose
    try:
        result = subprocess.run(['docker-compose', '--version'], capture_output=True, text=True, timeout=5)
        requirements['docker_compose'] = result.returncode == 0
        version = result.stdout.strip() if result.returncode == 0 else "Not found"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        requirements['docker_compose'] = False
        version = "Not found"
    
    status = "✅" if requirements['docker_compose'] else "❌"
    print(f"{status} Docker Compose: {version}")
    
    # Check available memory
    try:
        import psutil
        memory_gb = psutil.virtual_memory().total / (1024**3)
        requirements['memory'] = memory_gb >= 4
        status = "✅" if requirements['memory'] else "⚠️"
        print(f"{status} Available Memory: {memory_gb:.1f} GB")
    except ImportError:
        requirements['memory'] = True  # Assume OK if psutil not available
        print("ℹ️  Memory check skipped (psutil not available)")
    
    # Check disk space
    try:
        disk_usage = os.statvfs('.')
        free_gb = (disk_usage.f_frsize * disk_usage.f_bavail) / (1024**3)
        requirements['disk'] = free_gb >= 5
        status = "✅" if requirements['disk'] else "⚠️"
        print(f"{status} Free Disk Space: {free_gb:.1f} GB")
    except (OSError, AttributeError):
        requirements['disk'] = True  # Assume OK if check fails
        print("ℹ️  Disk space check skipped")
    
    return requirements

def setup_environment():
    """Setup environment configuration"""
    print("\n🔧 Setting up environment...\n")
    
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        # Copy example to actual env file
        with open(env_example, 'r') as src, open(env_file, 'w') as dst:
            dst.write(src.read())
        print("✅ Created .env file from template")
    
    # Check if user wants to configure News API
    print("📰 News API Configuration (Optional)")
    print("   The system works without an API key using sample data.")
    print("   Get a free key at: https://newsapi.org/")
    
    configure_api = input("\n🔑 Do you want to configure News API? (y/n): ").lower().strip()
    
    if configure_api in ['y', 'yes']:
        api_key = input("Enter your News API key: ").strip()
        if api_key:
            # Update .env file
            env_content = ""
            if env_file.exists():
                with open(env_file, 'r') as f:
                    env_content = f.read()
            
            if "NEWS_API_KEY=" in env_content:
                # Replace existing key
                lines = env_content.split('\n')
                for i, line in enumerate(lines):
                    if line.startswith("NEWS_API_KEY="):
                        lines[i] = f"NEWS_API_KEY={api_key}"
                env_content = '\n'.join(lines)
            else:
                # Add new key
                env_content += f"\nNEWS_API_KEY={api_key}\n"
            
            with open(env_file, 'w') as f:
                f.write(env_content)
            
            print("✅ News API key configured")
        else:
            print("⏭️  Skipping API key configuration")
    else:
        print("⏭️  Using sample data (JSON fallback)")

def docker_deployment():
    """Deploy using Docker Compose"""
    print("\n🐳 Starting Docker deployment...\n")
    
    try:
        # Check if containers are already running
        result = subprocess.run(
            ['docker-compose', 'ps', '-q'], 
            capture_output=True, text=True, timeout=10
        )
        
        if result.stdout.strip():
            print("📦 Existing containers found")
            restart = input("🔄 Restart existing containers? (y/n): ").lower().strip()
            if restart in ['y', 'yes']:
                print("🛑 Stopping existing containers...")
                subprocess.run(['docker-compose', 'down'], timeout=30)
        
        # Start services
        print("🚀 Starting services...")
        print("   This may take 5-10 minutes for first-time setup...")
        
        # Start in detached mode
        result = subprocess.run(
            ['docker-compose', 'up', '-d'], 
            timeout=300  # 5 minutes timeout
        )
        
        if result.returncode == 0:
            print("✅ Services started successfully")
            
            # Wait for services to be ready
            print("\n⏳ Waiting for services to be ready...")
            wait_for_services()
            
            return True
        else:
            print("❌ Failed to start services")
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Docker deployment timed out")
        return False
    except Exception as e:
        print(f"❌ Docker deployment failed: {e}")
        return False

def wait_for_services():
    """Wait for services to be healthy"""
    services = {
        'news-summarizer-app': 'http://localhost:8501/_stcore/health',
        'chroma-db': 'http://localhost:8002/api/v1/heartbeat',
        'ollama-server': 'http://localhost:11434/api/tags'
    }
    
    max_wait = 180  # 3 minutes
    start_time = time.time()
    
    try:
        import requests
        requests_available = True
    except ImportError:
        requests_available = False
        print("⚠️  Cannot check service health (requests not available)")
        time.sleep(30)  # Just wait a bit
        return
    
    for service, url in services.items():
        print(f"⏳ Checking {service}...")
        
        ready = False
        while not ready and (time.time() - start_time) < max_wait:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code in [200, 404]:  # 404 is OK for some endpoints
                    print(f"✅ {service} is ready")
                    ready = True
                else:
                    time.sleep(5)
            except requests.RequestException:
                time.sleep(5)
        
        if not ready:
            print(f"⚠️  {service} not responding (may still be starting)")

def local_setup():
    """Setup local development environment"""
    print("\n💻 Setting up local environment...\n")
    
    # Check Python virtual environment
    venv_path = Path("venv")
    if not venv_path.exists():
        print("🐍 Creating Python virtual environment...")
        try:
            result = subprocess.run([sys.executable, '-m', 'venv', 'venv'], timeout=60)
            if result.returncode == 0:
                print("✅ Virtual environment created")
            else:
                print("❌ Failed to create virtual environment")
                return False
        except subprocess.TimeoutExpired:
            print("⏰ Virtual environment creation timed out")
            return False
    
    # Install dependencies
    print("📦 Installing Python dependencies...")
    
    # Determine pip path
    if sys.platform == "win32":
        pip_path = venv_path / "Scripts" / "pip"
    else:
        pip_path = venv_path / "bin" / "pip"
    
    try:
        # Install requirements
        result = subprocess.run([
            str(pip_path), 'install', '-r', 'requirements.txt'
        ], timeout=300)
        
        if result.returncode == 0:
            print("✅ Dependencies installed")
        else:
            print("❌ Failed to install dependencies")
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Dependency installation timed out")
        return False
    
    # Provide instructions for manual service setup
    print("\n📋 Manual Service Setup Required:")
    print("   1. Install and start Ollama:")
    print("      - Visit: https://ollama.ai/download")
    print("      - Run: ollama serve")
    print("      - Pull models: ollama pull nomic-embed-text && ollama pull llama2")
    print("   2. Install and start ChromaDB:")
    print("      - Run: pip install chromadb")
    print("      - Start: chroma run --host localhost --port 8002")
    
    return True

def run_tests():
    """Run basic system tests"""
    print("\n🧪 Running system tests...\n")
    
    try:
        # Run the basic test script
        result = subprocess.run([sys.executable, 'test_basic.py'], timeout=120)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("⏰ Tests timed out")
        return False
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        return False

def show_status():
    """Show system status and access information"""
    print("\n📊 SYSTEM STATUS")
    print("="*50)
    
    # Check service URLs
    services = {
        "Web Interface": "http://localhost:8501",
        "API Documentation": "http://localhost:8000/docs",
        "ChromaDB": "http://localhost:8002",
        "Ollama": "http://localhost:11434"
    }
    
    try:
        import requests
        requests_available = True
    except ImportError:
        requests_available = False
    
    for name, url in services.items():
        if requests_available:
            try:
                response = requests.get(url, timeout=3)
                status = "✅ ONLINE" if response.status_code < 400 else "⚠️  ISSUES"
            except requests.RequestException:
                status = "❌ OFFLINE"
        else:
            status = "❓ UNKNOWN"
        
        print(f"{status:<12} {name:<20} {url}")
    
    print("\n🔗 QUICK ACCESS")
    print("="*50)
    print("📱 Main Application:     http://localhost:8501")
    print("📚 API Docs:             http://localhost:8000/docs")
    print("🔍 Health Check:         http://localhost:8501/_stcore/health")
    
    print("\n🚀 NEXT STEPS")
    print("="*50)
    print("1. Open your browser to: http://localhost:8501")
    print("2. Set your news preferences")
    print("3. Enter a topic or leave blank for general news")
    print("4. Click 'Generate Personalized Summary'")
    print("5. Review your personalized news summary!")

def show_logs():
    """Show Docker container logs"""
    print("\n📋 Showing recent logs...\n")
    
    try:
        subprocess.run(['docker-compose', 'logs', '--tail=50'], timeout=30)
    except subprocess.TimeoutExpired:
        print("⏰ Log retrieval timed out")
    except Exception as e:
        print(f"❌ Failed to get logs: {e}")

def main():
    """Main interactive setup"""
    parser = argparse.ArgumentParser(description='Personalized News Summarizer Quick Start')
    parser.add_argument('--docker', action='store_true', help='Use Docker deployment')
    parser.add_argument('--local', action='store_true', help='Use local development setup')
    parser.add_argument('--test', action='store_true', help='Run tests only')
    parser.add_argument('--status', action='store_true', help='Show status only')
    parser.add_argument('--logs', action='store_true', help='Show logs')
    
    args = parser.parse_args()
    
    print_banner()
    
    # Handle specific commands
    if args.test:
        return run_tests()
    
    if args.status:
        show_status()
        return True
    
    if args.logs:
        show_logs()
        return True
    
    # Check requirements
    requirements = check_requirements()
    
    # Determine deployment method
    if args.docker or (not args.local and requirements.get('docker', False) and requirements.get('docker_compose', False)):
        deployment_method = 'docker'
    elif args.local:
        deployment_method = 'local'
    else:
        print("\n🤔 Choose deployment method:")
        print("1. 🐳 Docker (Recommended) - Full automated setup")
        print("2. 💻 Local Development - Manual service setup required")
        
        choice = input("\nEnter choice (1 or 2): ").strip()
        deployment_method = 'docker' if choice == '1' else 'local'
    
    # Setup environment
    setup_environment()
    
    # Deploy based on method
    if deployment_method == 'docker':
        if not requirements.get('docker', False):
            print("❌ Docker is required but not available")
            print("   Please install Docker and Docker Compose")
            return False
        
        success = docker_deployment()
        if success:
            # Run basic tests
            print("\n🧪 Running quick validation...")
            time.sleep(10)  # Give services time to start
            test_success = run_tests()
            if not test_success:
                print("⚠️  Some tests failed, but system may still work")
            
            show_status()
            return True
        else:
            print("\n❌ Docker deployment failed")
            return False
    
    else:  # local setup
        success = local_setup()
        if success:
            print("\n✅ Local environment setup complete")
            print("\n⚠️  Remember to start Ollama and ChromaDB manually")
            print("   Then run: streamlit run app/main.py")
            return True
        else:
            print("\n❌ Local setup failed")
            return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎉 Setup complete! Enjoy your personalized news experience!")
        else:
            print("\n❌ Setup encountered issues. Check the logs above.")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)