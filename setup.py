#!/usr/bin/env python3
"""
Setup script for Natural Language Database Query Application
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)

def create_env_file():
    """Create .env file from template"""
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file and add your OpenAI API key")
    else:
        print("❌ env.example file not found")

def setup_database():
    """Setup database and sample data"""
    print("\n🗄️  Setting up database...")
    try:
        from setup_database import main as setup_db
        setup_db()
        print("✅ Database setup completed")
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    directories = ["templates", "static", "chroma_db"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    print("✅ Directories created")

def check_openai_key():
    """Check if OpenAI API key is configured"""
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("⚠️  OpenAI API key not configured")
        print("   Please edit .env file and add your OpenAI API key")
        return False
    print("✅ OpenAI API key configured")
    return True

def test_imports():
    """Test if all modules can be imported"""
    print("\n🧪 Testing imports...")
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import openai
        import chromadb
        import sentence_transformers
        print("✅ All dependencies imported successfully")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        sys.exit(1)

def main():
    """Main setup function"""
    print("🚀 Natural Language Database Query Application Setup")
    print("=" * 60)
    
    # Check Python version
    check_python_version()
    
    # Create directories
    create_directories()
    
    # Install dependencies
    install_dependencies()
    
    # Test imports
    test_imports()
    
    # Create .env file
    create_env_file()
    
    # Setup database
    setup_database()
    
    # Check OpenAI key
    has_api_key = check_openai_key()
    
    print("\n" + "=" * 60)
    print("🎉 Setup completed!")
    
    if has_api_key:
        print("\n✅ Ready to start the application!")
        print("\nTo start the server:")
        print("   uvicorn main:app --reload")
        print("\nThen open http://localhost:8000 in your browser")
    else:
        print("\n⚠️  Setup incomplete - OpenAI API key required")
        print("\nNext steps:")
        print("1. Get an OpenAI API key from https://platform.openai.com/api-keys")
        print("2. Edit .env file and add your API key")
        print("3. Run: uvicorn main:app --reload")
    
    print("\nExample queries to try:")
    print("• 'Show me all customers from California'")
    print("• 'What's the total revenue for this month?'")
    print("• 'Find products with low stock levels'")
    print("• 'Who are our top 10 customers by order value?'")

if __name__ == "__main__":
    main()
