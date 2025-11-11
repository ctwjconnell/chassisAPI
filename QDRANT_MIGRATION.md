# Qdrant Migration Guide

This guide explains how to migrate your vectors from PostgreSQL to Qdrant for much faster vector similarity search.

## 🚀 Why Migrate to Qdrant?

- **⚡ 100x Faster**: Sub-second search times vs 30+ seconds with PostgreSQL
- **🎯 Purpose-Built**: Designed specifically for vector operations
- **📈 Scalable**: Handles millions of vectors efficiently
- **🔧 Easy Setup**: No complex database administration required

## 📋 Prerequisites

1. **Install Dependencies**:
   ```bash
   uv sync
   ```

2. **Start Qdrant** (choose one option):

   **Option A: Docker (Recommended)**
   ```bash
   docker run -p 6333:6333 qdrant/qdrant
   ```

   **Option B: Local Installation**
   ```bash
   # Download from https://github.com/qdrant/qdrant/releases
   # Or use package manager
   ```

3. **Update Environment Variables**:
   ```bash
   cp env.example .env
   # Edit .env and add Qdrant configuration
   ```

## 🔄 Migration Process

### Step 1: Run the Migration Script

```bash
python migrate_to_qdrant.py
```

The script will:
- ✅ Check Qdrant and PostgreSQL connections
- 📊 Show current vector counts
- 🔄 Migrate vectors in batches (1000 at a time)
- 📈 Show progress and final statistics

### Step 2: Verify Migration

After migration, your search will automatically use Qdrant for vector operations while keeping all metadata in PostgreSQL.

## 🏗️ Architecture After Migration

```
┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │     Qdrant       │
│                 │    │                 │
│ • Threads       │    │ • Vectors       │
│ • Posts         │    │ • Embeddings    │
│ • Pages         │    │ • Similarity    │
│ • Images        │    │ • Fast Search   │
│ • Metadata      │    │                 │
└─────────────────┘    └─────────────────┘
         │                       │
         └───────────┬───────────┘
                     │
            ┌─────────────────┐
            │   RAG API        │
            │                 │
            │ • Fast Search   │
            │ • Metadata      │
            │ • Hybrid        │
            └─────────────────┘
```

## 🔧 Configuration

### Environment Variables

```bash
# Qdrant Configuration
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=chassis_embeddings

# Database Configuration (unchanged)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=chassis_db
DB_USER=postgres
DB_PASSWORD=your_password
```

### Qdrant Collection Settings

- **Distance Metric**: Cosine similarity
- **Vector Size**: 384 (all-MiniLM-L6-v2)
- **Index Type**: HNSW (automatic)
- **Collection Name**: `chassis_embeddings`

## 📊 Performance Comparison

| Metric | PostgreSQL pgvector | Qdrant |
|--------|-------------------|---------|
| **Search Time** | 30+ seconds | <100ms |
| **Index Setup** | Complex (DBA required) | Automatic |
| **Memory Usage** | 1GB+ for index | Optimized |
| **Scalability** | Limited | Excellent |
| **Maintenance** | High | Low |

## 🛠️ Troubleshooting

### Common Issues

1. **Qdrant Connection Failed**
   ```bash
   # Check if Qdrant is running
   curl http://localhost:6333/collections
   ```

2. **Migration Timeout**
   ```bash
   # Increase batch size in migrate_to_qdrant.py
   batch_size=500  # instead of 1000
   ```

3. **Memory Issues**
   ```bash
   # Reduce batch size or increase system memory
   ```

### Rollback Plan

If you need to rollback:
1. The migration script doesn't delete PostgreSQL data
2. Simply restart your API without Qdrant configuration
3. It will fall back to PostgreSQL vector search

## 🚀 Next Steps

After successful migration:

1. **Test the API**: Search should be much faster
2. **Monitor Performance**: Check Qdrant metrics
3. **Scale as Needed**: Qdrant handles millions of vectors easily

## 📚 Additional Resources

- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [Vector Similarity Search Guide](https://qdrant.tech/articles/vector-similarity-search/)
- [Performance Optimization](https://qdrant.tech/articles/optimize-performance/)

## 🆘 Support

If you encounter issues:
1. Check the migration script output
2. Verify Qdrant is running: `curl http://localhost:6333/health`
3. Check PostgreSQL connection
4. Review environment variables
