"""
RAG (Retrieval-Augmented Generation) System
Provides context-aware responses using ChromaDB and embeddings
"""
import os
import json
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGSystem:
    def __init__(self):
        self.collection_name = os.getenv("RAG_COLLECTION_NAME", "nl_query_context")
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.Client(Settings(
            persist_directory="./chroma_db",
            anonymized_telemetry=False
        ))
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(self.collection_name)
        except:
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "Natural language query context and examples"}
            )
        
        # Initialize with sample data if collection is empty
        if self.collection.count() == 0:
            self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize the collection with sample query examples and database schema"""
        
        # Sample query examples
        sample_queries = [
            {
                "text": "Show me all customers from California",
                "sql": "SELECT * FROM customers WHERE state = 'California'",
                "description": "Query to find customers by state",
                "category": "customer_query"
            },
            {
                "text": "What's the total revenue for this month?",
                "sql": "SELECT SUM(total_amount) as total_revenue FROM orders WHERE strftime('%Y-%m', order_date) = strftime('%Y-%m', 'now')",
                "description": "Calculate monthly revenue",
                "category": "revenue_query"
            },
            {
                "text": "Find products with low stock levels",
                "sql": "SELECT * FROM products WHERE stock_quantity < 10",
                "description": "Find products with low inventory",
                "category": "inventory_query"
            },
            {
                "text": "Who are our top 10 customers by order value?",
                "sql": "SELECT c.name, SUM(o.total_amount) as total_spent FROM customers c JOIN orders o ON c.id = o.customer_id GROUP BY c.id ORDER BY total_spent DESC LIMIT 10",
                "description": "Find top customers by spending",
                "category": "customer_analysis"
            },
            {
                "text": "Show me recent orders",
                "sql": "SELECT * FROM orders ORDER BY order_date DESC LIMIT 20",
                "description": "Get recent orders",
                "category": "order_query"
            },
            {
                "text": "What products are in the Electronics category?",
                "sql": "SELECT * FROM products WHERE category = 'Electronics'",
                "description": "Filter products by category",
                "category": "product_query"
            },
            {
                "text": "How many orders did each customer place?",
                "sql": "SELECT c.name, COUNT(o.id) as order_count FROM customers c LEFT JOIN orders o ON c.id = o.customer_id GROUP BY c.id, c.name",
                "description": "Count orders per customer",
                "category": "customer_analysis"
            },
            {
                "text": "Show me products with price greater than $100",
                "sql": "SELECT * FROM products WHERE price > 100",
                "description": "Filter products by price",
                "category": "product_query"
            }
        ]
        
        # Database schema information
        schema_info = [
            {
                "text": "customers table has columns: id, name, email, phone, address, city, state, country, created_at",
                "sql": "DESCRIBE customers",
                "description": "Customer table schema",
                "category": "schema"
            },
            {
                "text": "products table has columns: id, name, description, price, category, stock_quantity, sku, created_at",
                "sql": "DESCRIBE products",
                "description": "Product table schema",
                "category": "schema"
            },
            {
                "text": "orders table has columns: id, customer_id, order_date, total_amount, status, shipping_address, notes",
                "sql": "DESCRIBE orders",
                "description": "Order table schema",
                "category": "schema"
            },
            {
                "text": "order_items table has columns: id, order_id, product_id, quantity, unit_price, total_price",
                "sql": "DESCRIBE order_items",
                "description": "Order items table schema",
                "category": "schema"
            }
        ]
        
        # Combine all data
        all_data = sample_queries + schema_info
        
        # Add to collection
        texts = [item["text"] for item in all_data]
        metadatas = [{"sql": item["sql"], "description": item["description"], "category": item["category"]} 
                    for item in all_data]
        ids = [f"example_{i}" for i in range(len(all_data))]
        
        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"Initialized RAG system with {len(all_data)} examples")
    
    def retrieve_relevant_context(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context for a natural language query
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            context_items = []
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            )):
                context_items.append({
                    "text": doc,
                    "sql": metadata.get("sql", ""),
                    "description": metadata.get("description", ""),
                    "category": metadata.get("category", ""),
                    "similarity_score": 1 - distance,  # Convert distance to similarity
                    "rank": i + 1
                })
            
            return context_items
            
        except Exception as e:
            logger.error(f"Error retrieving context: {str(e)}")
            return []
    
    def add_query_example(self, natural_query: str, sql_query: str, 
                         description: str = "", category: str = "custom"):
        """
        Add a new query example to the RAG system
        """
        try:
            # Generate a unique ID
            count = self.collection.count()
            doc_id = f"custom_{count}"
            
            self.collection.add(
                documents=[natural_query],
                metadatas=[{
                    "sql": sql_query,
                    "description": description,
                    "category": category
                }],
                ids=[doc_id]
            )
            
            logger.info(f"Added new query example: {natural_query}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding query example: {str(e)}")
            return False
    
    def get_similar_queries(self, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Get similar queries from the collection
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=limit
            )
            
            similar_queries = []
            for doc, metadata, distance in zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            ):
                similar_queries.append({
                    "query": doc,
                    "sql": metadata.get("sql", ""),
                    "similarity": 1 - distance
                })
            
            return similar_queries
            
        except Exception as e:
            logger.error(f"Error getting similar queries: {str(e)}")
            return []
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the RAG collection
        """
        try:
            count = self.collection.count()
            
            # Get all metadata to analyze categories
            all_data = self.collection.get()
            categories = {}
            for metadata in all_data['metadatas']:
                category = metadata.get('category', 'unknown')
                categories[category] = categories.get(category, 0) + 1
            
            return {
                "total_examples": count,
                "categories": categories,
                "collection_name": self.collection_name,
                "embedding_model": "chromadb-default"
            }
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {str(e)}")
            return {"error": str(e)}
    
    def clear_collection(self):
        """
        Clear all data from the collection
        """
        try:
            self.chroma_client.delete_collection(self.collection_name)
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "Natural language query context and examples"}
            )
            logger.info("Collection cleared and recreated")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return False

# Global RAG instance
rag_system = RAGSystem()
