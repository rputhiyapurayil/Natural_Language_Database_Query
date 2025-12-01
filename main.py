"""
Main FastAPI Application
Natural Language Database Query Interface
"""
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import asyncio
import uuid
import logging
from datetime import datetime

# Import our modules
from models import create_tables, get_db, QueryLog
from llm_processor import llm_processor
from rag_system import rag_system
from mcp_server import mcp_protocol

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Natural Language Database Query",
    description="Query your database using natural language with MCP, LLM, and RAG",
    version="1.0.0"
)

# Templates and static files
templates = Jinja2Templates(directory="templates")

# Pydantic models
class QueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class QueryResponse(BaseModel):
    success: bool
    sql_query: Optional[str] = None
    data: Optional[List[Dict[str, Any]]] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None
    row_count: Optional[int] = None
    llm_response: Optional[str] = None
    context_used: Optional[List[Dict[str, Any]]] = None
    query_type: Optional[str] = None

class SuggestionRequest(BaseModel):
    partial_query: str

class SuggestionResponse(BaseModel):
    suggestions: List[str]

# Initialize database tables on startup
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    try:
        create_tables()
        logger.info("Database tables initialized")
        
        # Initialize RAG system
        stats = rag_system.get_collection_stats()
        logger.info(f"RAG system initialized with {stats.get('total_examples', 0)} examples")
        
    except Exception as e:
        logger.error(f"Startup error: {str(e)}")

# Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main web interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process natural language query"""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Process the query using LLM
        result = llm_processor.process_natural_language_query(
            request.query, 
            session_id
        )
        
        return QueryResponse(**result)
        
    except Exception as e:
        logger.error(f"Query processing error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/suggestions", response_model=SuggestionResponse)
async def get_suggestions(request: SuggestionRequest):
    """Get query suggestions based on partial input"""
    try:
        suggestions = llm_processor.get_query_suggestions(request.partial_query)
        return SuggestionResponse(suggestions=suggestions)
    except Exception as e:
        logger.error(f"Suggestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/schema")
async def get_schema():
    """Get database schema information"""
    try:
        schema_result = mcp_protocol.server.get_table_schema()
        return schema_result
    except Exception as e:
        logger.error(f"Schema error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sample-data/{table_name}")
async def get_sample_data(table_name: str, limit: int = 5):
    """Get sample data from a table"""
    try:
        result = mcp_protocol.server.get_sample_data(table_name, limit)
        return result
    except Exception as e:
        logger.error(f"Sample data error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/query-history")
async def get_query_history(limit: int = 20):
    """Get recent query history"""
    try:
        db = next(get_db())
        history = db.query(QueryLog).order_by(QueryLog.timestamp.desc()).limit(limit).all()
        
        history_data = []
        for log in history:
            history_data.append({
                "id": log.id,
                "natural_query": log.natural_language_query,
                "sql_query": log.sql_query,
                "execution_time": log.execution_time,
                "result_count": log.result_count,
                "success": log.success,
                "timestamp": log.timestamp.isoformat(),
                "error_message": log.error_message
            })
        
        return {"history": history_data}
        
    except Exception as e:
        logger.error(f"History error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/rag-stats")
async def get_rag_stats():
    """Get RAG system statistics"""
    try:
        stats = rag_system.get_collection_stats()
        return stats
    except Exception as e:
        logger.error(f"RAG stats error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/explain-query")
async def explain_query(request: QueryRequest):
    """Explain what a SQL query does"""
    try:
        explanation = llm_processor.explain_query(request.query)
        return {"explanation": explanation}
    except Exception as e:
        logger.error(f"Explanation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Endpoint not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
