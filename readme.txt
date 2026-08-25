========================================================================
PRODUCTION INCIDENT ANALYZER & RECOMMENDATION ENGINE
========================================================================

An asynchronous FastAPI microservice that generates semantic embeddings for IT
incidents using SentenceTransformers, performs top-K cosine similarity vector
searches via PostgreSQL (pgvector), and delivers AI-driven root cause analysis
and resolution plans via the Groq API (Llama 3.3).


------------------------------------------------------------------------
1. ARCHITECTURE & TECH STACK
------------------------------------------------------------------------
- Python 3.14 / FastAPI (Asynchronous Web Framework)
- SQLAlchemy (Async Engine) & asyncpg (PostgreSQL Driver)
- Pydantic v2 (Request/Response Validation & Data Models)
- PostgreSQL + pgvector (Vector Database for 384-dim Embeddings)
- SentenceTransformers (`all-MiniLM-L6-v2` Embedding Model)
- Groq API (`llama-3.3-70b-versatile` LLM Inference)
- Loguru (Structured Async Logging)


------------------------------------------------------------------------
2. PREREQUISITES
------------------------------------------------------------------------
- Python 3.14+
- PostgreSQL server (v15+) with `pgvector` extension installed
- Groq API Key (https://console.groq.com)
- 8 GB RAM local hardware (Offloads LLM inference to cloud endpoints)


------------------------------------------------------------------------
3. ENVIRONMENT SETUP
------------------------------------------------------------------------
1. Create and activate a Python virtual environment:
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

2. Install dependencies:
   pip install fastapi uvicorn sqlalchemy asyncpg sentence-transformers groq loguru pydantic

3. Configure Environment Variables (.env):
   DATABASE_URL=postgresql+asyncpg://<USER>:<PASSWORD>@<HOST>:<PORT>/<DATABASE>
   GROQ_API_KEY=your_groq_api_key_here


------------------------------------------------------------------------
4. DATABASE INITIALIZATION
------------------------------------------------------------------------
The service manages database setup on startup via FastAPI's async lifespan
context manager (`init_db()`), enabling the `vector` extension and running
`Base.metadata.create_all()` automatically.

Manual Schema DDL (Optional):
-----------------------------
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS ticket_details (
    id SERIAL PRIMARY KEY,
    ticket_id VARCHAR(50) UNIQUE,
    application_name VARCHAR(100) NOT NULL,
    summary TEXT NOT NULL,
    description TEXT NOT NULL,
    severity VARCHAR(20) DEFAULT 'MEDIUM',
    root_cause TEXT,
    resolution_steps TEXT,
    embedding vector(384),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);


------------------------------------------------------------------------
5. RUNNING THE APPLICATION
------------------------------------------------------------------------
Start the server using Uvicorn:
   uvicorn main:app --reload --host 0.0.0.0 --port 8000

Access Interactive Swagger Documentation:
   http://localhost:8000/docs


------------------------------------------------------------------------
6. API USAGE
------------------------------------------------------------------------
Trigger AI Incident Resolution
------------------------------
Endpoint: POST /tickets/analyze

Payload Format:
{
  "application_name": "CheckoutService",
  "summary": "Database connection pool exhausted under heavy checkout traffic",
  "description": "Users encountering 504 timeouts. Connection pool limit reached in SQLAlchemy with leaked idle sessions.",
  "severity": "HIGH"
}

Sample Output Response:
{
  "status": "success",
  "matched_tickets_count": 3,
  "matched_tickets": [
    {
      "ticket_id": "INC-89022",
      "summary": "Database connection pool exhaustion leading to transaction timeouts",
      "resolution_steps": "1. Restart payment worker service instances..."
    }
  ],
  "ai_suggested_resolution": "### Quick Mitigation Plan...\n..."
}


------------------------------------------------------------------------
7. PROJECT STRUCTURE
------------------------------------------------------------------------
.
├── main.py                   # FastAPI app entry point & lifespan handler
├── infrastructure/
│   ├── database.py           # Engine setup, init_db, & get_db_session generator
│   ├── models.py             # SQLAlchemy ORM models with pgvector column
│   └── repository.py         # Data access methods (ticket CRUD & vector similarity search)
├── services/
│   ├── embeddings.py         # SentenceTransformer vector embedding pipeline
│   └── matcher.py            # Cosine similarity logic & Groq LLM integration
└── README.txt                # System documentation