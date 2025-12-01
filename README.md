# Natural Language Database Query Application

A powerful application that allows users to query databases using natural language, powered by MCP (Model Context Protocol), LLM, and RAG (Retrieval-Augmented Generation).

## 🌟 Features

- **Natural Language Queries**: Ask questions in plain English
- **MCP Integration**: Uses Model Context Protocol for efficient database operations
- **LLM Powered**: Leverages OpenAI GPT for query understanding and SQL generation
- **RAG System**: Retrieval-Augmented Generation for enhanced context using ChromaDB
- **Web Interface**: Beautiful, responsive web interface for querying
- **Query Suggestions**: AI-powered suggestions as you type
- **Query History**: Track and review previous queries
- **Multiple Database Support**: Works with SQLite, PostgreSQL, MySQL, etc.
- **Real-time Processing**: Fast query execution with progress indicators

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

```bash
# Clone or download the project
cd NL_DB_QUERY

# Run the automated setup script
python setup.py
```

### Option 2: Manual Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Environment**:
   ```bash
   cp env.example .env
   # Edit .env with your OpenAI API key
   ```

3. **Initialize Database**:
   ```bash
   python setup_database.py
   ```

4. **Start the Application**:
   ```bash
   uvicorn main:app --reload
   ```

5. **Open Browser**: Navigate to `http://localhost:8000`

## 🔧 Prerequisites

- Python 3.8 or higher
- OpenAI API key (get one from [OpenAI Platform](https://platform.openai.com/api-keys))
- 2GB+ RAM (for embedding models)

## 📋 Configuration

Edit `.env` file to configure:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional (defaults provided)
DATABASE_URL=sqlite:///./nl_query.db
RAG_COLLECTION_NAME=nl_query_context
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
MAX_TOKENS=1000
TEMPERATURE=0.1
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Interface │    │   FastAPI App  │    │   MCP Server    │
│   (HTML/JS)     │◄──►│   (main.py)    │◄──►│ (mcp_server.py) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │  LLM Processor  │    │   Database      │
                       │(llm_processor.py)│    │ (SQLAlchemy)    │
                       └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   RAG System    │
                       │ (rag_system.py) │
                       └─────────────────┘
```

### Components:

- **MCP Server**: Handles database operations through Model Context Protocol
- **LLM Integration**: Processes natural language queries using OpenAI GPT
- **RAG System**: Provides context-aware responses using ChromaDB and embeddings
- **FastAPI Backend**: RESTful API for web interface
- **SQLAlchemy**: Database ORM for multiple database support

## 💬 Example Queries

Try these natural language queries:

### Customer Queries
- "Show me all customers from California"
- "Find customers who haven't placed any orders"
- "Who are our top 10 customers by order value?"

### Product Queries
- "What products are available?"
- "Find products with low stock levels"
- "Show me products in the Electronics category"
- "What products cost more than $100?"

### Order Queries
- "Show me recent orders"
- "What's the total revenue for this month?"
- "How many orders did each customer place?"
- "Find orders with high value"

### Analytics Queries
- "What's our average order value?"
- "Which products are most popular?"
- "Show me monthly sales trends"

## 🧪 Testing

Run the test suite to verify everything works:

```bash
python test_queries.py
```

This will test:
- API endpoints
- Natural language query processing
- Query suggestions
- Database operations

## 📊 Database Schema

The application comes with a sample e-commerce database:

### Tables:
- **customers**: Customer information (name, email, address, etc.)
- **products**: Product catalog (name, price, category, stock, etc.)
- **orders**: Order records (customer, date, total, status, etc.)
- **order_items**: Order line items (product, quantity, price, etc.)
- **query_logs**: Query execution history

## 🔌 API Endpoints

- `POST /api/query` - Process natural language query
- `POST /api/suggestions` - Get query suggestions
- `GET /api/schema` - Get database schema
- `GET /api/sample-data/{table}` - Get sample data
- `GET /api/query-history` - Get query history
- `GET /api/rag-stats` - Get RAG system statistics
- `POST /api/explain-query` - Explain SQL query
- `GET /api/health` - Health check

## 🛠️ Development

### Project Structure:
```
NL_DB_QUERY/
├── main.py              # FastAPI application
├── models.py            # Database models
├── mcp_server.py        # MCP server implementation
├── llm_processor.py     # LLM integration
├── rag_system.py        # RAG system
├── setup_database.py   # Database setup
├── setup.py            # Automated setup script
├── test_queries.py     # Test suite
├── templates/          # HTML templates
│   └── index.html      # Main web interface
├── requirements.txt     # Python dependencies
├── env.example         # Environment template
└── README.md           # This file
```

### Adding New Features:

1. **New Query Types**: Add examples to `rag_system.py`
2. **Database Tables**: Update models in `models.py`
3. **API Endpoints**: Add routes in `main.py`
4. **UI Components**: Modify `templates/index.html`

## 🐛 Troubleshooting

### Common Issues:

1. **OpenAI API Key Error**:
   - Ensure your API key is correctly set in `.env`
   - Check your OpenAI account has sufficient credits

2. **Database Connection Error**:
   - Run `python setup_database.py` to initialize
   - Check database file permissions

3. **Import Errors**:
   - Run `pip install -r requirements.txt`
   - Ensure Python 3.8+ is being used

4. **Slow Query Processing**:
   - Check internet connection (for OpenAI API)
   - Consider using a faster embedding model

### Logs:
- Application logs are printed to console
- Query execution logs are stored in `query_logs` table
- RAG system logs are in ChromaDB

## 📈 Performance Tips

1. **Optimize Queries**: Use specific filters to reduce result sets
2. **Batch Operations**: Process multiple queries together when possible
3. **Caching**: RAG system caches similar queries for faster responses
4. **Database Indexing**: Add indexes for frequently queried columns

## 🔒 Security Considerations

- Never commit `.env` files with API keys
- Use environment variables in production
- Implement rate limiting for production use
- Validate and sanitize all user inputs
- Use HTTPS in production

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review the test suite output
- Open an issue on GitHub

---

**Happy Querying! 🎉**
