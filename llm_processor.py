"""
LLM Integration for Natural Language Processing
Handles conversion of natural language to SQL queries using OpenAI GPT
"""
import os
import json
import asyncio
from typing import Dict, List, Any, Optional
from openai import OpenAI
import logging
from dotenv import load_dotenv
from rag_system import rag_system
from mcp_server import mcp_protocol

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMQueryProcessor:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-3.5-turbo"
        self.max_tokens = int(os.getenv("MAX_TOKENS", "1000"))
        self.temperature = float(os.getenv("TEMPERATURE", "0.1"))
        
        # Get database schema for context
        self.db_schema = self._get_database_schema()
    
    def _get_database_schema(self) -> str:
        """Get database schema information for LLM context"""
        try:
            schema_result = mcp_protocol.server.get_table_schema()
            if "tables" in schema_result:
                schema_text = "Database Schema:\n"
                for table in schema_result["tables"]:
                    table_schema = mcp_protocol.server.get_table_schema(table)
                    if "columns" in table_schema:
                        schema_text += f"\n{table} table:\n"
                        for col in table_schema["columns"]:
                            schema_text += f"  - {col['column_name']} ({col['data_type']})\n"
                return schema_text
            return "Database schema not available"
        except Exception as e:
            logger.error(f"Error getting database schema: {str(e)}")
            return "Database schema not available"
    
    def process_natural_language_query(self, query: str, user_session: str = None) -> Dict[str, Any]:
        """
        Process natural language query and convert to SQL
        """
        try:
            # Get relevant context from RAG system
            context_items = rag_system.retrieve_relevant_context(query, n_results=3)
            
            # Build context for LLM
            context_text = self._build_context(context_items)
            
            # Create prompt for LLM
            prompt = self._create_prompt(query, context_text)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Parse response
            llm_response = response.choices[0].message.content.strip()
            
            # Extract SQL query from response
            sql_query = self._extract_sql_query(llm_response)
            
            # Validate SQL query
            validation_result = mcp_protocol.server.validate_query(sql_query)
            
            if not validation_result.get("valid", False):
                return {
                    "success": False,
                    "error": f"Generated SQL is invalid: {validation_result.get('error', 'Unknown error')}",
                    "llm_response": llm_response,
                    "sql_query": sql_query
                }
            
            # Execute the query
            execution_result = mcp_protocol.server.execute_query(sql_query)
            
            # Update query log with natural language query
            self._update_query_log(query, sql_query, execution_result, user_session)
            
            # Add successful query to RAG system if it's new
            if execution_result.get("success", False):
                self._add_to_rag_if_new(query, sql_query)
            
            return {
                "success": execution_result.get("success", False),
                "sql_query": sql_query,
                "llm_response": llm_response,
                "data": execution_result.get("data"),
                "error": execution_result.get("error"),
                "execution_time": execution_result.get("execution_time"),
                "row_count": execution_result.get("row_count"),
                "context_used": context_items,
                "query_type": self._classify_query_type(query)
            }
            
        except Exception as e:
            logger.error(f"Error processing natural language query: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "query": query
            }
    
    def _build_context(self, context_items: List[Dict[str, Any]]) -> str:
        """Build context text from RAG results"""
        if not context_items:
            return "No relevant examples found."
        
        context_text = "Relevant examples:\n"
        for item in context_items:
            context_text += f"- Query: {item['text']}\n"
            context_text += f"  SQL: {item['sql']}\n"
            context_text += f"  Description: {item['description']}\n\n"
        
        return context_text
    
    def _create_prompt(self, query: str, context_text: str) -> str:
        """Create prompt for LLM"""
        prompt = f"""
Database Schema:
{self.db_schema}

{context_text}

Natural Language Query: {query}

Please convert this natural language query to SQL. Follow these guidelines:
1. Use proper SQL syntax
2. Include appropriate WHERE clauses for filtering
3. Use JOINs when needed to connect related tables
4. Use appropriate aggregate functions (SUM, COUNT, AVG, etc.) when needed
5. Order results appropriately (e.g., ORDER BY for rankings)
6. Limit results when appropriate (e.g., "top 10" queries)

Return only the SQL query, no explanations.
"""
        return prompt
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for LLM"""
        return """You are an expert SQL developer who converts natural language queries to SQL. 
You have access to a database with customers, products, orders, and order_items tables.
Always generate valid SQL queries that follow best practices.
Focus on accuracy and efficiency in your SQL generation."""
    
    def _extract_sql_query(self, llm_response: str) -> str:
        """Extract SQL query from LLM response"""
        # Look for SQL query in the response
        lines = llm_response.split('\n')
        sql_lines = []
        in_sql = False
        
        for line in lines:
            line = line.strip()
            if line.upper().startswith(('SELECT', 'WITH', 'INSERT', 'UPDATE', 'DELETE')):
                in_sql = True
            
            if in_sql:
                sql_lines.append(line)
                
                # Stop at semicolon or empty line
                if line.endswith(';') or line == '':
                    break
        
        sql_query = ' '.join(sql_lines).strip()
        
        # Remove semicolon if present
        if sql_query.endswith(';'):
            sql_query = sql_query[:-1]
        
        return sql_query
    
    def _classify_query_type(self, query: str) -> str:
        """Classify the type of query"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['total', 'sum', 'count', 'average', 'avg', 'maximum', 'minimum']):
            return "aggregate"
        elif any(word in query_lower for word in ['top', 'best', 'highest', 'lowest', 'rank']):
            return "ranking"
        elif any(word in query_lower for word in ['show', 'list', 'find', 'get']):
            return "selection"
        elif any(word in query_lower for word in ['insert', 'add', 'create']):
            return "insertion"
        elif any(word in query_lower for word in ['update', 'modify', 'change']):
            return "update"
        elif any(word in query_lower for word in ['delete', 'remove']):
            return "deletion"
        else:
            return "general"
    
    def _update_query_log(self, natural_query: str, sql_query: str, 
                         execution_result: Dict[str, Any], user_session: str = None):
        """Update query log with natural language query"""
        try:
            from models import SessionLocal, QueryLog
            db = SessionLocal()
            
            # Find the most recent log entry and update it
            log_entry = db.query(QueryLog).filter(
                QueryLog.sql_query == sql_query
            ).order_by(QueryLog.timestamp.desc()).first()
            
            if log_entry:
                log_entry.natural_language_query = natural_query
                if user_session:
                    log_entry.user_session = user_session
                db.commit()
            
            db.close()
        except Exception as e:
            logger.error(f"Error updating query log: {str(e)}")
    
    def _add_to_rag_if_new(self, natural_query: str, sql_query: str):
        """Add query to RAG system if it's significantly different from existing ones"""
        try:
            # Check if similar queries exist
            similar_queries = rag_system.get_similar_queries(natural_query, limit=1)
            
            if not similar_queries or similar_queries[0]['similarity'] < 0.8:
                # Add as new example
                rag_system.add_query_example(
                    natural_query,
                    sql_query,
                    description=f"User query: {natural_query[:50]}...",
                    category="user_generated"
                )
                logger.info("Added new query example to RAG system")
        except Exception as e:
            logger.error(f"Error adding to RAG: {str(e)}")
    
    def get_query_suggestions(self, partial_query: str) -> List[str]:
        """Get query suggestions based on partial input"""
        try:
            # Get similar queries from RAG
            similar_queries = rag_system.get_similar_queries(partial_query, limit=5)
            
            suggestions = []
            for item in similar_queries:
                if item['similarity'] > 0.3:  # Only include reasonably similar queries
                    suggestions.append(item['query'])
            
            return suggestions[:3]  # Return top 3 suggestions
            
        except Exception as e:
            logger.error(f"Error getting query suggestions: {str(e)}")
            return []
    
    def explain_query(self, sql_query: str) -> str:
        """Explain what a SQL query does in natural language"""
        try:
            prompt = f"""
Explain this SQL query in simple, natural language:

{sql_query}

Provide a clear explanation of what this query does, including:
1. What data it retrieves
2. Any filtering or conditions applied
3. How the data is organized or sorted
4. Any calculations or aggregations performed

Keep the explanation concise and easy to understand.
"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that explains SQL queries in simple terms."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Error explaining query: {str(e)}")
            return f"Error explaining query: {str(e)}"

# Global LLM processor instance
llm_processor = LLMQueryProcessor()
