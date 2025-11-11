# Chassis RAG API

A comprehensive RAG (Retrieval Augmented Generation) API built with FastAPI and PostgreSQL, designed for content management and intelligent retrieval.

## Features

- **Vector Search**: Semantic search using embeddings with PostgreSQL vector support
- **RAG Generation**: Generate answers using retrieved context
- **Content Management**: Full CRUD operations for threads, posts, pages, and images
- **Embedding Management**: Automatic chunking and embedding of content
- **Local Embeddings**: Uses Sentence Transformers with all-MiniLM-L6-v2 for local embedding generation
- **GPU Support**: Automatic GPU acceleration when available

## Database Schema

The API supports the following entities:
- **Threads**: Discussion threads with metadata
- **Posts**: Individual posts within threads
- **Pages**: Pagination of posts within threads
- **Images**: Images associated with posts
- **Chunked Embeddings**: Vector embeddings for RAG functionality

## Installation

### Prerequisites

- Python 3.8 or higher
- PostgreSQL database
- [uv](https://github.com/astral-sh/uv) package manager (recommended)

### Install uv (if not already installed)

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or with pip
pip install uv
```

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd chassisApi
```

2. Install dependencies with uv:
```bash
# Install the project and dependencies
uv sync

# Or install in development mode with dev dependencies
uv sync --dev
```

3. Set up environment variables:
```bash
cp env.example .env
# Edit .env with your configuration
```

4. Set up the database:
```bash
# Create your PostgreSQL database
createdb chassis_db

# Update the database configuration in your .env file
```

5. Run the application:
```bash
# Using uv
uv run python run.py

# Or activate the virtual environment and run directly
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python run.py
```

## Configuration

### Environment Variables

- `DB_HOST`: Database host (default: localhost)
- `DB_PORT`: Database port (default: 5432)
- `DB_NAME`: Database name (default: chassis_db)
- `DB_USER`: Database username (default: postgres)
- `DB_PASSWORD`: Database password
- `EMBEDDING_MODEL`: Sentence Transformer model (default: all-MiniLM-L6-v2)
- `EMBEDDING_DIMENSIONS`: Embedding dimensions (default: 384 for all-MiniLM-L6-v2)
- `OPENAI_API_KEY`: OpenAI API key (only needed for RAG generation, not embeddings)
- `CHUNK_SIZE`: Text chunk size for embeddings (default: 1000)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 200)

## API Endpoints

### RAG Endpoints

- `POST /rag/search` - Search for similar content using vector similarity
- `POST /rag/generate` - Generate answers using RAG
- `POST /rag/embed-post/{post_id}` - Create embeddings for a specific post
- `POST /rag/embed-unvectorized` - Batch embed unvectorized posts

### Content Management

#### Threads
- `GET /threads/` - List all threads
- `POST /threads/` - Create a new thread
- `GET /threads/{thread_id}` - Get specific thread
- `PUT /threads/{thread_id}` - Update thread
- `DELETE /threads/{thread_id}` - Delete thread
- `GET /threads/{thread_id}/posts` - Get thread with posts
- `GET /threads/{thread_id}/pages` - Get thread with pages

#### Posts
- `GET /posts/` - List posts (with optional filtering)
- `POST /posts/` - Create a new post
- `GET /posts/{post_id}` - Get specific post
- `PUT /posts/{post_id}` - Update post
- `DELETE /posts/{post_id}` - Delete post
- `GET /posts/search/{search_term}` - Search posts by content
- `GET /posts/unvectorized/list` - Get unvectorized posts

#### Pages
- `GET /pages/` - List pages
- `POST /pages/` - Create a new page
- `GET /pages/{page_id}` - Get specific page
- `PUT /pages/{page_id}` - Update page
- `DELETE /pages/{page_id}` - Delete page

#### Images
- `GET /images/` - List images
- `POST /images/` - Create a new image
- `GET /images/{image_id}` - Get specific image
- `PUT /images/{image_id}` - Update image
- `DELETE /images/{image_id}` - Delete image

## Usage Examples

### Search for Similar Content

```python
import requests

response = requests.post("http://localhost:8000/rag/search", json={
    "query": "machine learning algorithms",
    "limit": 10,
    "threshold": 0.7
})

results = response.json()
```

### Generate RAG Answer

```python
response = requests.post("http://localhost:8000/rag/generate", json={
    "query": "What are the benefits of using vector databases?",
    "context_limit": 5,
    "max_tokens": 500,
    "temperature": 0.7
})

answer = response.json()
```

### Create a Thread

```python
response = requests.post("http://localhost:8000/threads/", json={
    "url": "https://example.com/thread/1",
    "title": "Machine Learning Discussion",
    "post_count": 0,
    "pages": 0
})
```

## Development

### Running in Development Mode

```bash
# Using uv
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Or with the virtual environment activated
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Database Migrations

The application uses SQLAlchemy with automatic table creation. For production, consider using Alembic for migrations.

### Testing

```bash
# Using uv
uv run pytest

# Or with the virtual environment activated
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pytest
```

## Production Deployment

1. Set up a production PostgreSQL database
2. Configure proper CORS and security settings
3. Use a production WSGI server like Gunicorn
4. Set up proper logging and monitoring
5. Configure environment variables securely

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

MIT License
