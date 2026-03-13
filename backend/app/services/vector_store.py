import faiss
import numpy as np
import pandas as pd
from pinecone import Pinecone
from typing import List, Dict, Any
import os
import pickle
from ..core.config import settings

class HybridStore:
    def __init__(self):
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        self.namespace = settings.PINECONE_NAMESPACE
        self.cache_path = os.path.join(settings.DATA_DIR, "vector_cache.pkl")
        
        # Local FAISS index
        self.dim = settings.EMBEDDING_DIM
        self.faiss_index = faiss.IndexFlatIP(self.dim) # Inner Product for Cosine Similarity
        
        # Metadata mapping: faiss_id -> product_metadata
        self.metadata = {}

    def sync(self, force_refresh: bool = False):
        # 1. Try loading from local cache first
        if not force_refresh and os.path.exists(self.cache_path):
            print(f"Loading vectors from local cache: {self.cache_path}...")
            try:
                with open(self.cache_path, 'rb') as f:
                    cache_data = pickle.load(f)
                    self.metadata = cache_data['metadata']
                    vectors_np = cache_data['vectors']
                    
                self.faiss_index = faiss.IndexFlatIP(self.dim)
                self.faiss_index.add(vectors_np)
                print(f"Instantly loaded {len(vectors_np)} vectors from cache.")
                return
            except Exception as e:
                print(f"Cache load failed: {e}. Falling back to Pinecone sync.")

        # 2. Sync from Pinecone (Cloud)
        print(f"Syncing vectors from Pinecone index: {self.index_name}...")
        try:
            index = self.pc.Index(self.index_name)
            
            # Fetch all vectors (paging if necessary)
            # For 7.5k items, we can fetch in large chunks
            # Fetch all vectors
            # Note: For Pinecone v3+, use include_values=True instead of include_vectors=True
            # Use a non-zero vector since cosine distance with zero vector isn't well-defined
            dummy_vector = [0.1] * self.dim
            
            results = index.query(
                vector=dummy_vector,
                top_k=10000,
                include_values=True,
                include_metadata=True,
                namespace=self.namespace
            )
            
            vectors = []
            temp_metadata = {}
            for match in results['matches']:
                if 'values' in match and match['values']:
                    vectors.append(match['values'])
                    # Store metadata for mapping back
                    temp_metadata[len(vectors)-1] = {
                        "id": match['id'],
                        **match['metadata']
                    }
            
            if vectors:
                vectors_np = np.array(vectors).astype('float32')
                
                # Normalize for Cosine Similarity
                faiss.normalize_L2(vectors_np)
                
                self.metadata = temp_metadata
                self.faiss_index = faiss.IndexFlatIP(self.dim)
                self.faiss_index.add(vectors_np)
                
                # 3. Save to local cache for next time
                os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
                with open(self.cache_path, 'wb') as f:
                    pickle.dump({'metadata': self.metadata, 'vectors': vectors_np}, f)
                
                print(f"Successfully synced {len(vectors)} vectors and saved to cache.")
            else:
                print(f"No vectors found in namespace '{self.namespace}'.")
                
        except Exception as e:
            import traceback
            print(f"Sync failed: {e}. Falling back to empty index.")
            traceback.print_exc()

    def search(self, query_embeddings: np.ndarray, k: int = 12) -> List[List[Dict[str, Any]]]:
        # Normalize queries for Cosine Similarity
        query_np = query_embeddings.astype('float32')
        faiss.normalize_L2(query_np)
        
        # Search locally in FAISS (very fast)
        scores, indices = self.faiss_index.search(query_np, k)
        
        batch_results = []
        for i in range(len(query_embeddings)):
            results = []
            for score, idx in zip(scores[i], indices[i]):
                if idx == -1: continue
                
                meta = self.metadata.get(idx, {})
                results.append({
                    "id": meta.get("id"),
                    "score": float(score),
                    "metadata": meta
                })
            batch_results.append(results)
            
        return batch_results
