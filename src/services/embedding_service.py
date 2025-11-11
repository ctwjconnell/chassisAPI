import os
import numpy as np
from typing import List, Optional
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import asyncio
import torch

class EmbeddingService:
    """Service for generating and managing vector embeddings using Sentence Transformers"""
    
    def __init__(self):
        self.model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.dimensions = 384  # all-MiniLM-L6-v2 produces 384-dimensional embeddings
        
        # Initialize the model
        self._load_model()
    
    def _load_model(self):
        """Load the Sentence Transformer model"""
        try:
            print(f"Loading Sentence Transformer model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name, device=self.device)
            print(f"Model loaded successfully on device: {self.device}")
        except Exception as e:
            print(f"Error loading model: {e}")
            raise Exception(f"Failed to load Sentence Transformer model: {str(e)}")
    
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text"""
        try:
            # Run the embedding generation in a thread to avoid blocking
            embedding = await asyncio.to_thread(
                self.model.encode, 
                text, 
                convert_to_tensor=False
            )
            return embedding.tolist()
        except Exception as e:
            raise Exception(f"Sentence Transformer embedding generation failed: {str(e)}")
    
    async def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            # Run the batch embedding generation in a thread
            embeddings = await asyncio.to_thread(
                self.model.encode,
                texts,
                convert_to_tensor=False,
                batch_size=32  # Process in batches for memory efficiency
            )
            return [embedding.tolist() for embedding in embeddings]
        except Exception as e:
            raise Exception(f"Sentence Transformer batch embedding generation failed: {str(e)}")
    
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between two embeddings"""
        try:
            # Convert to numpy arrays and reshape for sklearn
            emb1 = np.array(embedding1).reshape(1, -1)
            emb2 = np.array(embedding2).reshape(1, -1)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(emb1, emb2)[0][0]
            return float(similarity)
        except Exception as e:
            raise Exception(f"Similarity calculation failed: {str(e)}")
    
    def calculate_similarities(self, query_embedding: List[float], embeddings: List[List[float]]) -> List[float]:
        """Calculate similarities between query and multiple embeddings"""
        try:
            query_emb = np.array(query_embedding).reshape(1, -1)
            embeddings_array = np.array(embeddings)
            
            similarities = cosine_similarity(query_emb, embeddings_array)[0]
            return similarities.tolist()
        except Exception as e:
            raise Exception(f"Batch similarity calculation failed: {str(e)}")

# Global instance
embedding_service = EmbeddingService()
