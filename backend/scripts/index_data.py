import pandas as pd
import numpy as np
import torch
from transformers import AutoProcessor, CLIPVisionModelWithProjection
from PIL import Image
from pinecone import Pinecone, ServerlessSpec
from tqdm import tqdm
import os
import sys
from dotenv import load_dotenv

# Add parent dir to path to import app items if needed
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.core.config import settings

def index():
    load_dotenv()
    
    # 1. Load Data
    csv_path = "data/products_enriched.csv"
    if not os.path.exists(csv_path):
        print(f"CSV not found: {csv_path}")
        return
    
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} products.")
    
    # 2. Initialize Model (Standard PyTorch for indexing is fine)
    model_id = settings.MODEL_ID
    print(f"Loading model {model_id}...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = CLIPVisionModelWithProjection.from_pretrained(model_id).to(device)
    processor = AutoProcessor.from_pretrained(model_id)
    
    # 3. Initialize Pinecone
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index_name = settings.PINECONE_INDEX_NAME
    
    # Create index if it doesn't exist
    if index_name not in pc.list_indexes().names():
        print(f"Creating Pinecone index: {index_name}...")
        pc.create_index(
            name=index_name,
            dimension=settings.EMBEDDING_DIM,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1")
        )
    
    index = pc.Index(index_name)
    
    # 4. Processing Loop
    batch_size = 32
    vectors_to_upsert = []
    
    for i in tqdm(range(0, len(df), batch_size)):
        batch_df = df.iloc[i : i + batch_size]
        
        images = []
        valid_indices = []
        
        for idx, row in batch_df.iterrows():
            # Adjust path if needed. image_path in CSV is usually /Clothes_Dataset/...
            # Local path should be data/Clothes_Dataset/...
            img_path = os.path.join(settings.DATA_DIR, row['image_path'].lstrip('/'))
            
            try:
                if os.path.exists(img_path):
                    img = Image.open(img_path).convert("RGB")
                    images.append(img)
                    valid_indices.append(idx)
                else:
                    print(f"Image not found: {img_path}")
            except Exception as e:
                print(f"Error loading {img_path}: {e}")
        
        if not images:
            continue
            
        # Generate Embeddings
        with torch.no_grad():
            inputs = processor(images=images, return_tensors="pt").to(device)
            outputs = model(**inputs)
            embeddings = outputs.image_embeds
            embeddings = embeddings / embeddings.norm(p=2, dim=-1, keepdim=True)
            embeddings = embeddings.cpu().numpy()
            
        # Prepare for Pinecone
        for j, idx in enumerate(valid_indices):
            row = df.loc[idx]
            vector_id = str(row['id'])
            
            # Metadata to store in Pinecone
            metadata = {
                "name": str(row['name']),
                "brand": str(row['brand']),
                "price": float(row['price']),
                "category": str(row['category']),
                "image_path": str(row['image_path']),
                "color": str(row.get('color', ''))
            }
            
            vectors_to_upsert.append({
                "id": vector_id,
                "values": embeddings[j].tolist(),
                "metadata": metadata
            })
            
        # Upsert in batches
        if len(vectors_to_upsert) >= 100:
            index.upsert(vectors=vectors_to_upsert, namespace=settings.PINECONE_NAMESPACE)
            vectors_to_upsert = []
            
    # Final upsert
    if vectors_to_upsert:
        index.upsert(vectors=vectors_to_upsert, namespace=settings.PINECONE_NAMESPACE)
        
    print("Indexing complete!")

if __name__ == "__main__":
    index()
