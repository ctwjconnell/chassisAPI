import os
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from ..models.chunked_embedding import ChunkedEmbedding
from ..models.post import Post
from ..models.thread import Thread
from ..models.page import Page
from ..schemas.rag import RAGSearchRequest, RAGSearchResult, RAGGenerateRequest, RAGGenerateResponse
from .embedding_service import embedding_service
from .qdrant_service import qdrant_service
import asyncio

class RAGService:
    """Service for Retrieval Augmented Generation operations"""
    
    def __init__(self):
        self.embedding_service = embedding_service
        self.openai_client = None
        self._openai_available = False
        
        # Check if OpenAI is available
        try:
            import openai
            self._openai_available = True
        except ImportError:
            print("Warning: OpenAI package not installed. RAG generation will be limited.")
            self._openai_available = False
    
    async def search_similar_content(
        self, 
        db: Session, 
        request: RAGSearchRequest
    ) -> List[RAGSearchResult]:
        """Search for similar content using Qdrant vector search"""
        
        try:
            # Generate embedding for the query
            query_embedding = await self.embedding_service.generate_embedding(request.query)
            
            # Search in Qdrant
            qdrant_results = await qdrant_service.search_similar(
                query_vector=query_embedding,
                limit=request.limit,
                score_threshold=request.threshold
            )
            
            # Convert Qdrant results to RAGSearchResult objects
            search_results = []
            for result in qdrant_results:
                payload = result["payload"]
                print(f"Debug: Qdrant payload keys: {list(payload.keys())}")
                print(f"Debug: Qdrant payload: {payload}")
                
                # Get data from Qdrant payload
                post_id = payload.get("post_id")
                thread_id = payload.get("thread_id")
                vehicle_type = payload.get("vehicle_type")
                
                # Use chunked text directly from Qdrant payload
                content = payload.get("chunk_text") or payload.get("text") or payload.get("content", "")
                year = payload.get("year")
                thread_title = payload.get("thread_title")
                
                search_results.append(RAGSearchResult(
                    content=content,
                    similarity_score=float(result["score"]),
                    post_id=post_id,
                    thread_id=thread_id,
                    thread_title=thread_title,
                    page_number=None,    # Not available
                    year=year
                ))
            
            return search_results
            
        except Exception as e:
            print(f"Error in Qdrant search: {e}")
            # Return empty results if Qdrant fails - no fallback to PostgreSQL
            return []
    
    
    async def generate_answer(
        self, 
        db: Session, 
        request: RAGGenerateRequest
    ) -> RAGGenerateResponse:
        """Generate an answer using RAG"""
        
        # Search for relevant content
        search_request = RAGSearchRequest(
            query=request.query,
            limit=request.context_limit,
            threshold=0.7
        )
        
        sources = await self.search_similar_content(db, search_request)
        
        if not sources:
            return RAGGenerateResponse(
                answer="I couldn't find relevant information to answer your question.",
                sources=[],
                query=request.query
            )
        
        # Prepare context from sources
        context = "\n\n".join([
            f"Source {i+1} (Score: {source.similarity_score:.3f}):\n{source.content}"
            for i, source in enumerate(sources)
        ])
        
        # Generate answer using OpenAI
        if not self._openai_available:
            return RAGGenerateResponse(
                answer="OpenAI package not available. Please install openai package for RAG generation.",
                sources=sources,
                query=request.query
            )
        
        if not self.openai_client and os.getenv("OPENAI_API_KEY"):
            try:
                from openai import OpenAI
                self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            except ImportError:
                return RAGGenerateResponse(
                    answer="OpenAI package not available. Please install openai package for RAG generation.",
                    sources=sources,
                    query=request.query
                )
        
        if not self.openai_client:
            return RAGGenerateResponse(
                answer="OpenAI client not configured. Please set OPENAI_API_KEY.",
                sources=sources,
                query=request.query
            )
        
        try:
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that answers questions based on the provided context. Use only the information from the context to answer questions. If the context doesn't contain enough information, say so."
                    },
                    {
                        "role": "user",
                        "content": f"Context:\n{context}\n\nQuestion: {request.query}\n\nPlease provide a comprehensive answer based on the context above."
                    }
                ],
                max_tokens=request.max_tokens,
                temperature=request.temperature
            )
            
            answer = response.choices[0].message.content
            
            return RAGGenerateResponse(
                answer=answer,
                sources=sources,
                query=request.query
            )
            
        except Exception as e:
            return RAGGenerateResponse(
                answer=f"Error generating answer: {str(e)}",
                sources=sources,
                query=request.query
            )
    
    async def chunk_and_embed_post(
        self, 
        db: Session, 
        post_id: str, 
        content: str
    ) -> List[ChunkedEmbedding]:
        """Chunk a post and create embeddings for each chunk"""
        
        # Chunk the content
        chunks = self._chunk_text(content)
        
        # Generate embeddings for all chunks
        chunk_texts = [chunk["text"] for chunk in chunks]
        embeddings = await self.embedding_service.generate_embeddings_batch(chunk_texts)
        
        # Create ChunkedEmbedding records in PostgreSQL
        chunked_embeddings = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            chunked_embedding = ChunkedEmbedding(
                post_id=post_id,
                chunk_index=chunk["index"],
                chunk_text=chunk["text"],
                vector=embedding
            )
            db.add(chunked_embedding)
            chunked_embeddings.append(chunked_embedding)
        
        db.commit()
        
        # Also store in Qdrant for fast search
        try:
            # Get post metadata for Qdrant payload
            post = db.query(Post).filter(Post.id == post_id).first()
            if post:
                # Prepare points for Qdrant
                points = []
                for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                    points.append({
                        "id": f"chunk_{chunked_embeddings[i].id}",
                        "vector": embedding,
                        "payload": {
                            "chunk_id": chunked_embeddings[i].id,
                            "post_id": post_id,
                            "chunk_index": chunk["index"],
                            "chunk_text": chunk["text"],
                            "thread_id": post.thread_id,
                            "year": post.year
                        }
                    })
                
                # Store in Qdrant
                await qdrant_service.upsert_vectors(points)
                print(f"Stored {len(points)} vectors in Qdrant for post {post_id}")
                
        except Exception as e:
            print(f"Warning: Failed to store vectors in Qdrant: {e}")
            # Continue without failing - PostgreSQL storage succeeded
        
        return chunked_embeddings
    
    def _chunk_text(self, text: str, chunk_size: int = None, chunk_overlap: int = None) -> List[dict]:
        """Split text into overlapping chunks"""
        chunk_size = chunk_size or int(os.getenv("CHUNK_SIZE", "1000"))
        chunk_overlap = chunk_overlap or int(os.getenv("CHUNK_OVERLAP", "200"))
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            chunks.append({
                "index": chunk_index,
                "text": chunk_text.strip()
            })
            
            start = end - chunk_overlap
            chunk_index += 1
            
            # Prevent infinite loop
            if start >= len(text):
                break
        
        return chunks

# Global instance
rag_service = RAGService()
