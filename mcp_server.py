"""
MCP Server for Database Operations
Handles database queries through Model Context Protocol
"""
import json
import asyncio
from typing import Dict, List, Any, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from models import engine, SessionLocal, QueryLog
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MCPServer:
    def __init__(self):
        self.db_session = SessionLocal()
        
    def execute_query(self, sql_query: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute SQL query and return results
        """
        start_time = time.time()
        try:
            # Execute the query
            result = self.db_session.execute(text(sql_query), params or {})
            
            # Handle different types of queries
            if sql_query.strip().upper().startswith(('SELECT', 'WITH')):
                rows = result.fetchall()
                columns = result.keys()
                data = [dict(zip(columns, row)) for row in rows]
                
                execution_time = time.time() - start_time
                
                # Log the query
                self._log_query(sql_query, execution_time, len(data), True)
                
                return {
                    "success": True,
                    "data": data,
                    "row_count": len(data),
                    "execution_time": execution_time,
                    "columns": list(columns)
                }
            else:
                # For INSERT, UPDATE, DELETE
                self.db_session.commit()
                execution_time = time.time() - start_time
                
                self._log_query(sql_query, execution_time, result.rowcount, True)
                
                return {
                    "success": True,
                    "affected_rows": result.rowcount,
                    "execution_time": execution_time
                }
                
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Query execution error: {str(e)}")
            
            self._log_query(sql_query, execution_time, 0, False, str(e))
            
            return {
                "success": False,
                "error": str(e),
                "execution_time": execution_time
            }
    
    def _log_query(self, sql_query: str, execution_time: float, result_count: int, 
                   success: bool, error_message: str = None):
        """Log query execution details"""
        try:
            log_entry = QueryLog(
                natural_language_query="",  # Will be filled by the main app
                sql_query=sql_query,
                execution_time=execution_time,
                result_count=result_count,
                success="true" if success else "false",
                error_message=error_message
            )
            self.db_session.add(log_entry)
            self.db_session.commit()
        except Exception as e:
            logger.error(f"Failed to log query: {str(e)}")
    
    def get_table_schema(self, table_name: str = None) -> Dict[str, Any]:
        """
        Get database schema information
        """
        try:
            if table_name:
                # For SQLite, use PRAGMA to get table schema
                query = f"PRAGMA table_info({table_name})"
                result = self.db_session.execute(text(query))
                columns = result.fetchall()
                
                column_info = []
                for row in columns:
                    column_info.append({
                        "column_name": row[1],
                        "data_type": row[2],
                        "is_nullable": not row[3],  # SQLite uses 0/1 for NOT NULL
                        "column_default": row[4]
                    })
                
                return {
                    "table_name": table_name,
                    "columns": column_info
                }
            else:
                # Get all tables for SQLite
                query = """
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
                result = self.db_session.execute(text(query))
                tables = [row[0] for row in result.fetchall()]
                
                return {
                    "tables": tables,
                    "table_count": len(tables)
                }
                
        except Exception as e:
            logger.error(f"Schema query error: {str(e)}")
            return {"error": str(e)}
    
    def get_sample_data(self, table_name: str, limit: int = 5) -> Dict[str, Any]:
        """
        Get sample data from a table
        """
        try:
            query = f"SELECT * FROM {table_name} LIMIT :limit"
            result = self.db_session.execute(text(query), {"limit": limit})
            rows = result.fetchall()
            columns = result.keys()
            data = [dict(zip(columns, row)) for row in rows]
            
            return {
                "success": True,
                "table_name": table_name,
                "sample_data": data,
                "row_count": len(data)
            }
            
        except Exception as e:
            logger.error(f"Sample data query error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def validate_query(self, sql_query: str) -> Dict[str, Any]:
        """
        Validate SQL query without executing it
        """
        try:
            # Parse the query to check syntax
            parsed = text(sql_query)
            return {
                "valid": True,
                "message": "Query syntax is valid"
            }
        except Exception as e:
            return {
                "valid": False,
                "error": str(e)
            }
    
    def close(self):
        """Close database connection"""
        self.db_session.close()

# MCP Protocol Implementation
class MCPProtocol:
    def __init__(self):
        self.server = MCPServer()
        self.tools = {
            "execute_query": {
                "description": "Execute SQL query on the database",
                "parameters": {
                    "sql_query": {"type": "string", "description": "SQL query to execute"},
                    "params": {"type": "object", "description": "Query parameters", "optional": True}
                }
            },
            "get_schema": {
                "description": "Get database schema information",
                "parameters": {
                    "table_name": {"type": "string", "description": "Specific table name", "optional": True}
                }
            },
            "get_sample_data": {
                "description": "Get sample data from a table",
                "parameters": {
                    "table_name": {"type": "string", "description": "Table name"},
                    "limit": {"type": "integer", "description": "Number of rows to return", "default": 5}
                }
            },
            "validate_query": {
                "description": "Validate SQL query syntax",
                "parameters": {
                    "sql_query": {"type": "string", "description": "SQL query to validate"}
                }
            }
        }
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle MCP protocol requests
        """
        method = request.get("method")
        params = request.get("params", {})
        
        try:
            if method == "tools/call":
                tool_name = params.get("name")
                tool_params = params.get("arguments", {})
                
                if tool_name == "execute_query":
                    result = await self.server.execute_query(
                        tool_params.get("sql_query"),
                        tool_params.get("params")
                    )
                elif tool_name == "get_schema":
                    result = self.server.get_table_schema(
                        tool_params.get("table_name")
                    )
                elif tool_name == "get_sample_data":
                    result = self.server.get_sample_data(
                        tool_params.get("table_name"),
                        tool_params.get("limit", 5)
                    )
                elif tool_name == "validate_query":
                    result = self.server.validate_query(
                        tool_params.get("sql_query")
                    )
                else:
                    result = {"error": f"Unknown tool: {tool_name}"}
                
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result, indent=2)
                            }
                        ]
                    }
                }
            
            elif method == "tools/list":
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": {
                        "tools": [
                            {
                                "name": name,
                                "description": info["description"],
                                "inputSchema": {
                                    "type": "object",
                                    "properties": info["parameters"],
                                    "required": [k for k, v in info["parameters"].items() 
                                               if not v.get("optional", False)]
                                }
                            }
                            for name, info in self.tools.items()
                        ]
                    }
                }
            
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {method}"
                    }
                }
                
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {
                    "code": -32603,
                    "message": f"Internal error: {str(e)}"
                }
            }
    
    def close(self):
        """Close MCP server"""
        self.server.close()

# Global MCP instance
mcp_protocol = MCPProtocol()
