import os
import pickle
import threading
import logging
from typing import List, Dict, Any, Optional
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from config import settings

logger = logging.getLogger(__name__)

# Global embedding model instance (singleton pattern)
_embedding_model_instance = None
_embedding_model_lock = threading.Lock()

def get_embedding_model():
    """Get or create embedding model instance (thread-safe singleton)"""
    global _embedding_model_instance
    
    if _embedding_model_instance is None:
        with _embedding_model_lock:
            if _embedding_model_instance is None:
                try:
                    # Try to load model with proper device handling
                    import torch
                    device = 'cuda' if torch.cuda.is_available() else 'cpu'
                    _embedding_model_instance = SentenceTransformer(
                        settings.EMBEDDING_MODEL,
                        device=device
                    )
                    logger.info(f"Embedding model loaded successfully on device: {device}")
                except Exception as e:
                    logger.warning(f"Error loading embedding model with device specification: {e}")
                    # Fallback: try loading without explicit device
                    try:
                        _embedding_model_instance = SentenceTransformer(settings.EMBEDDING_MODEL)
                        logger.info("Embedding model loaded with default settings")
                    except Exception as e2:
                        logger.error(f"Failed to load embedding model: {e2}")
                        raise RuntimeError(f"Cannot initialize embedding model: {e2}")
    
    return _embedding_model_instance


class VectorStoreManager:
    """Manage FAISS vector store for each chatbot"""
    
    def __init__(self):
        # Use singleton embedding model instead of creating new instance
        try:
            self.embedding_model = get_embedding_model()
            self.dimension = settings.VECTOR_DIMENSION
        except Exception as e:
            logger.error(f"Error initializing VectorStoreManager: {e}")
            # Fallback to avoid complete failure
            self.embedding_model = None
            self.dimension = settings.VECTOR_DIMENSION
    
    def get_vector_store_path(self, bot_id: str) -> str:
        """Get path for chatbot's vector store"""
        bot_dir = os.path.join(settings.VECTOR_STORE_PATH, bot_id)
        os.makedirs(bot_dir, exist_ok=True)
        return bot_dir
    
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create embeddings for texts"""
        if self.embedding_model is None:
            raise RuntimeError("Embedding model not initialized")
        embeddings = self.embedding_model.encode(texts, convert_to_numpy=True)
        return embeddings
    
    def load_or_create_index(self, bot_id: str) -> tuple:
        """Load existing index or create new one"""
        index_path = os.path.join(self.get_vector_store_path(bot_id), "index.faiss")
        metadata_path = os.path.join(self.get_vector_store_path(bot_id), "metadata.pkl")
        
        if os.path.exists(index_path) and os.path.exists(metadata_path):
            # Load existing index
            index = faiss.read_index(index_path)
            with open(metadata_path, 'rb') as f:
                metadata = pickle.load(f)
            return index, metadata
        else:
            # Create new index
            index = faiss.IndexFlatL2(self.dimension)
            metadata = []
            return index, metadata
    
    def save_index(self, bot_id: str, index: faiss.Index, metadata: List[Dict]):
        """Save index and metadata"""
        index_path = os.path.join(self.get_vector_store_path(bot_id), "index.faiss")
        metadata_path = os.path.join(self.get_vector_store_path(bot_id), "metadata.pkl")
        
        faiss.write_index(index, index_path)
        with open(metadata_path, 'wb') as f:
            pickle.dump(metadata, f)
    
    def add_documents(self, bot_id: str, texts: List[str], metadatas: Optional[List[Dict]] = None):
        """Add documents to vector store"""
        if not texts:
            return
        
        # Create embeddings
        embeddings = self.create_embeddings(texts)
        
        # Load or create index
        index, existing_metadata = self.load_or_create_index(bot_id)
        
        # Add vectors to index
        index.add(embeddings)
        
        # Update metadata
        if metadatas is None:
            metadatas = [{"text": text} for text in texts]
        else:
            for i, meta in enumerate(metadatas):
                meta["text"] = texts[i]
        
        existing_metadata.extend(metadatas)
        
        # Save index
        self.save_index(bot_id, index, existing_metadata)
    
    def search(self, bot_id: str, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if top_k is None:
            top_k = settings.TOP_K_RESULTS
        
        # Load index
        index, metadata = self.load_or_create_index(bot_id)
        
        if index.ntotal == 0:
            print(f"   ⚠️  Vector store is EMPTY for bot {bot_id}!")
            print(f"   Make sure documents are uploaded and processed.")
            return []
        
        print(f"   Vector store has {index.ntotal} vectors")
        
        # Create query embedding
        query_embedding = self.create_embeddings([query])
        
        # Search
        distances, indices = index.search(query_embedding, min(top_k, index.ntotal))
        
        # Prepare results
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(metadata):
                # Convert L2 distance to similarity score (0-1 range)
                similarity = 1 / (1 + distance)
                
                print(f"   Match {i+1}: similarity={similarity:.3f}, distance={distance:.3f}, threshold={settings.SIMILARITY_THRESHOLD}")
                
                if similarity >= settings.SIMILARITY_THRESHOLD:
                    result = metadata[idx].copy()
                    result["score"] = float(similarity)
                    result["distance"] = float(distance)
                    results.append(result)
                else:
                    print(f"     → Rejected (below threshold)")
        
        print(f"   ✅ Returning {len(results)} results above threshold\n")
        return results
    
    def delete_vector_store(self, bot_id: str):
        """Delete vector store for a chatbot"""
        import shutil
        store_path = self.get_vector_store_path(bot_id)
        if os.path.exists(store_path):
            shutil.rmtree(store_path)
    
    def get_stats(self, bot_id: str) -> Dict[str, Any]:
        """Get statistics about vector store"""
        try:
            index, metadata = self.load_or_create_index(bot_id)
            return {
                "total_vectors": index.ntotal,
                "total_chunks": len(metadata),
                "dimension": self.dimension
            }
        except Exception as e:
            logger.error(f"Error getting stats for bot {bot_id}: {e}")
            # Return zero stats instead of failing
            return {
                "total_vectors": 0,
                "total_chunks": 0,
                "dimension": self.dimension
            }
