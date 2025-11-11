import os
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from qdrant_client.http import models
import asyncio
from ..config.database import engine
from sqlalchemy import text

class QdrantService:
    """Service for Qdrant vector database operations"""
    
    def __init__(self):
        self.host = os.getenv("QDRANT_HOST", "localhost")
        self.port = int(os.getenv("QDRANT_PORT", "6333"))
        self.api_key = os.getenv("QDRANT_API_KEY")
        self.collection_name = os.getenv("QDRANT_COLLECTION", "chassis_embeddings")
        self.vector_size = int(os.getenv("EMBEDDING_DIMENSIONS", "384"))
        
        # Initialize Qdrant client - handle URL format and API key
        if self.host.startswith(("http://", "https://")):
            # Use URL parameter for full URLs with API key
            if self.api_key:
                self.client = QdrantClient(
                    url=self.host, 
                    api_key=self.api_key,
                    timeout=10.0  # 10 second timeout
                )
            else:
                self.client = QdrantClient(
                    url=self.host,
                    timeout=10.0  # 10 second timeout
                )
        else:
            # Use host/port for simple connections
            if self.api_key:
                self.client = QdrantClient(
                    host=self.host, 
                    port=self.port, 
                    api_key=self.api_key,
                    timeout=10.0  # 10 second timeout
                )
            else:
                self.client = QdrantClient(
                    host=self.host, 
                    port=self.port,
                    timeout=10.0  # 10 second timeout
                )
        
        # Ensure collection exists (lazy initialization)
        self._collection_ensured = False
    
    def _ensure_collection(self):
        """Create collection if it doesn't exist"""
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            collection_names = [col.name for col in collections.collections]
            
            if self.collection_name not in collection_names:
                print(f"Creating Qdrant collection: {self.collection_name}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE
                    )
                )
                print(f"Collection {self.collection_name} created successfully")
            else:
                print(f"Collection {self.collection_name} already exists")
        except Exception as e:
            print(f"Error ensuring collection: {e}")
            raise
    
    async def search_similar(
        self, 
        query_vector: List[float], 
        limit: int = 10, 
        score_threshold: float = 0.7,
        filter_conditions: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar vectors in Qdrant"""
        try:
            # Ensure collection exists on first use
            if not self._collection_ensured:
                self._ensure_collection()
                self._collection_ensured = True
            # Build filter if provided
            search_filter = None
            if filter_conditions:
                conditions = []
                for field, value in filter_conditions.items():
                    conditions.append(
                        FieldCondition(
                            key=field,
                            match=MatchValue(value=value)
                        )
                    )
                search_filter = Filter(must=conditions)
            
            # Perform search
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
                score_threshold=score_threshold,
                query_filter=search_filter
            )
            
            # Convert results to our format
            results = []
            for result in search_results:
                results.append({
                    "id": result.id,
                    "score": result.score,
                    "payload": result.payload
                })
            
            return results
            
        except Exception as e:
            print(f"Error searching in Qdrant: {e}")
            raise
    
    async def upsert_vectors(
        self, 
        points: List[Dict[str, Any]]
    ) -> bool:
        """Insert or update vectors in Qdrant"""
        try:
            # Convert to Qdrant PointStruct format
            qdrant_points = []
            for point in points:
                qdrant_points.append(
                    PointStruct(
                        id=point["id"],
                        vector=point["vector"],
                        payload=point["payload"]
                    )
                )
            
            # Upsert points
            self.client.upsert(
                collection_name=self.collection_name,
                points=qdrant_points
            )
            
            return True
            
        except Exception as e:
            print(f"Error upserting vectors: {e}")
            raise
    
    async def delete_vectors(
        self, 
        point_ids: List[str]
    ) -> bool:
        """Delete vectors from Qdrant"""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.PointIdsList(points=point_ids)
            )
            return True
            
        except Exception as e:
            print(f"Error deleting vectors: {e}")
            raise
    
    async def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection"""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": info.config.params.vectors.size,
                "vectors_count": info.vectors_count,
                "indexed_vectors_count": info.indexed_vectors_count,
                "points_count": info.points_count,
                "segments_count": info.segments_count,
                "status": info.status
            }
        except Exception as e:
            print(f"Error getting collection info: {e}")
            return {}
    
    async def migrate_from_postgresql(
        self, 
        batch_size: int = 1000,
        start_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Migrate vectors from PostgreSQL to Qdrant"""
        try:
            print("Starting migration from PostgreSQL to Qdrant...")
            
            # Get total count
            with engine.connect() as conn:
                result = conn.execute(text("SELECT COUNT(*) FROM chunked_embeddings"))
                total_count = result.fetchone()[0]
                print(f"Total embeddings to migrate: {total_count:,}")
            
            migrated_count = 0
            batch_count = 0
            
            # Process in batches
            while True:
                # Get batch from PostgreSQL
                with engine.connect() as conn:
                    query = text("""
                        SELECT 
                            ce.id,
                            ce.post_id,
                            ce.chunk_text,
                            ce.vector,
                            p.thread_id,
                        FROM chunked_embeddings ce
                        JOIN posts p ON ce.post_id = p.id::text
                        WHERE ce.id > :start_id
                        ORDER BY ce.id
                        LIMIT :batch_size
                    """)
                    
                    result = conn.execute(
                        query, 
                        {
                            "start_id": start_id or 0,
                            "batch_size": batch_size
                        }
                    )
                    
                    rows = result.fetchall()
                    
                    if not rows:
                        break
                    
                    # Convert to Qdrant format
                    points = []
                    for row in rows:
                        points.append({
                            "id": f"chunk_{row.id}",
                            "vector": row.vector,
                            "payload": {
                                "chunk_id": row.id,
                                "post_id": row.post_id,
                                "chunk_index": row.chunk_index,
                                "chunk_text": row.chunk_text,
                                "thread_id": row.thread_id,
                                "year": row.year
                            }
                        })
                    
                    # Upsert to Qdrant
                    await self.upsert_vectors(points)
                    
                    migrated_count += len(points)
                    batch_count += 1
                    start_id = rows[-1].id
                    
                    print(f"Migrated batch {batch_count}: {len(points)} vectors (Total: {migrated_count:,}/{total_count:,})")
            
            print(f"Migration completed! Migrated {migrated_count:,} vectors in {batch_count} batches")
            
            return {
                "total_migrated": migrated_count,
                "batches_processed": batch_count,
                "success": True
            }
            
        except Exception as e:
            print(f"Error during migration: {e}")
            return {
                "error": str(e),
                "success": False
            }

# Global instance
qdrant_service = QdrantService()
