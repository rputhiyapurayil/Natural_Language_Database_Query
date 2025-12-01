"""
Test script for Natural Language Database Query Application
"""
import asyncio
import requests
import json
import time
from setup_database import main as setup_db

def test_api_endpoints():
    """Test all API endpoints"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing Natural Language Database Query Application")
    print("=" * 60)
    
    # Test health check
    print("\n1. Testing Health Check...")
    try:
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")
    
    # Test schema endpoint
    print("\n2. Testing Schema Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/schema")
        if response.status_code == 200:
            schema = response.json()
            print("✅ Schema endpoint working")
            print(f"   Tables found: {schema.get('table_count', 0)}")
        else:
            print(f"❌ Schema endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Schema endpoint error: {str(e)}")
    
    # Test sample data endpoint
    print("\n3. Testing Sample Data Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/sample-data/customers?limit=3")
        if response.status_code == 200:
            data = response.json()
            print("✅ Sample data endpoint working")
            print(f"   Sample records: {data.get('row_count', 0)}")
        else:
            print(f"❌ Sample data endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Sample data endpoint error: {str(e)}")
    
    # Test query history endpoint
    print("\n4. Testing Query History Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/query-history?limit=5")
        if response.status_code == 200:
            history = response.json()
            print("✅ Query history endpoint working")
            print(f"   History records: {len(history.get('history', []))}")
        else:
            print(f"❌ Query history endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Query history endpoint error: {str(e)}")
    
    # Test RAG stats endpoint
    print("\n5. Testing RAG Stats Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/rag-stats")
        if response.status_code == 200:
            stats = response.json()
            print("✅ RAG stats endpoint working")
            print(f"   Context examples: {stats.get('total_examples', 0)}")
        else:
            print(f"❌ RAG stats endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ RAG stats endpoint error: {str(e)}")

def test_natural_language_queries():
    """Test natural language queries"""
    base_url = "http://localhost:8000"
    
    print("\n6. Testing Natural Language Queries...")
    print("-" * 40)
    
    test_queries = [
        "Show me all customers",
        "What products are available?",
        "How many orders do we have?",
        "Show me customers from California",
        "What's the total revenue?",
        "Find products with low stock",
        "Who are our top customers?"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Testing: '{query}'")
        try:
            response = requests.post(
                f"{base_url}/api/query",
                json={"query": query},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print(f"   ✅ Success: {result.get('row_count', 0)} rows returned")
                    print(f"   📊 SQL: {result.get('sql_query', 'N/A')[:50]}...")
                    print(f"   ⏱️  Time: {result.get('execution_time', 0):.3f}s")
                else:
                    print(f"   ❌ Failed: {result.get('error', 'Unknown error')}")
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Small delay between queries
        time.sleep(1)

def test_suggestions():
    """Test query suggestions"""
    base_url = "http://localhost:8000"
    
    print("\n7. Testing Query Suggestions...")
    print("-" * 40)
    
    test_partials = [
        "show me",
        "customers",
        "products with",
        "total"
    ]
    
    for partial in test_partials:
        print(f"\nTesting suggestions for: '{partial}'")
        try:
            response = requests.post(
                f"{base_url}/api/suggestions",
                json={"partial_query": partial},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                suggestions = result.get('suggestions', [])
                print(f"   ✅ Found {len(suggestions)} suggestions")
                for suggestion in suggestions[:3]:  # Show first 3
                    print(f"      • {suggestion}")
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")

def main():
    """Main test function"""
    print("🚀 Starting Natural Language Database Query Tests")
    print("Make sure the application is running on http://localhost:8000")
    print("You can start it with: uvicorn main:app --reload")
    
    input("\nPress Enter to continue with tests...")
    
    # Setup database if needed
    print("\n📊 Setting up database...")
    try:
        setup_db()
        print("✅ Database setup completed")
    except Exception as e:
        print(f"⚠️  Database setup warning: {str(e)}")
    
    # Run tests
    test_api_endpoints()
    test_natural_language_queries()
    test_suggestions()
    
    print("\n" + "=" * 60)
    print("🎉 Testing completed!")
    print("\nTo use the application:")
    print("1. Make sure you have set your OpenAI API key in the .env file")
    print("2. Start the server: uvicorn main:app --reload")
    print("3. Open http://localhost:8000 in your browser")
    print("4. Try asking questions like:")
    print("   • 'Show me all customers from California'")
    print("   • 'What's the total revenue for this month?'")
    print("   • 'Find products with low stock levels'")

if __name__ == "__main__":
    main()
