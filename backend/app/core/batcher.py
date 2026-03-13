import asyncio
import time
from typing import List, Dict, Any, Tuple
from PIL import Image
import io
import numpy as np
from .config import settings

class InferenceBatcher:
    def __init__(self, inference_service, vector_service):
        self.inference_service = inference_service
        self.vector_service = vector_service
        self.queue = asyncio.Queue()
        self.worker_task = None

    async def start(self):
        self.worker_task = asyncio.create_task(self.worker())
        print("Dynamic Batcher started.")

    async def stop(self):
        if self.worker_task:
            self.worker_task.cancel()
            await asyncio.gather(self.worker_task, return_exceptions=True)

    async def process(self, image_bytes: bytes, k: int = 12) -> List[Dict[str, Any]]:
        # Create a future to wait for the result
        future = asyncio.get_event_loop().create_future()
        
        # Load image to Pillow
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        # Add to queue
        await self.queue.put((image, k, future))
        
        # Wait for the worker to resolve the future
        return await future

    async def worker(self):
        while True:
            # Wait for at least one item
            item = await self.queue.get()
            batch = [item]
            
            start_time = time.time()
            
            # Try to grab more items within time/size limits
            while len(batch) < settings.MAX_BATCH_SIZE:
                remaining_time = settings.MAX_WAIT_TIME - (time.time() - start_time)
                if remaining_time <= 0:
                    break
                    
                try:
                    # Non-blocking get
                    next_item = await asyncio.wait_for(self.queue.get(), timeout=remaining_time)
                    batch.append(next_item)
                except asyncio.TimeoutError:
                    break
            
            # Process the batch
            try:
                images = [b[0] for b in batch]
                k_val = batch[0][1] # Use first k for simplicity or adjust as needed
                futures = [b[2] for b in batch]
                
                print(f"Processing batch of size {len(batch)}...")
                
                # 1. Run ONNX Inference
                embeddings = self.inference_service.embed_batch(images)
                
                # 1.5 Run Zero-Shot Classification
                # This adds minimal overhead (dot products)
                attributes = self.inference_service.classify_attributes_batch(embeddings)
                
                # --- HYBRID SEARCH LOGIC ---
                for i in range(len(embeddings)):
                    det_color = attributes[i].get("color")
                    color_score = attributes[i].get("color_score", 0)
                    if det_color and color_score > 0.22:
                         color_vec = self.inference_service.get_attribute_embedding("color", det_color)
                         if color_vec is not None:
                             COLOR_WEIGHT = 0.4
                             boosted_emb = embeddings[i] + (COLOR_WEIGHT * color_vec)
                             norm = np.linalg.norm(boosted_emb)
                             if norm > 0:
                                 embeddings[i] = boosted_emb / norm
                # ---------------------------

                # 2. Run Local FAISS Search
                results = self.vector_service.search(embeddings, k=k_val)
                
                # 3. Resolve futures
                for i, (future, res) in enumerate(zip(futures, results)):
                    if not future.done():
                        # Return tuple: (search_results, detected_attributes, embedding)
                        future.set_result((res, attributes[i], embeddings[i].tolist()))
                        
            except Exception as e:
                print(f"Batch processing error: {e}")
                for _, _, future in batch:
                    if not future.done():
                        future.set_exception(e)
            finally:
                for _ in range(len(batch) - 1): # Account for first item already got
                    self.queue.task_done()
                self.queue.task_done()
