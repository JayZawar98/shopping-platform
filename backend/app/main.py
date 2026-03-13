from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from .core.config import settings
from .core.batcher import InferenceBatcher
from .services.inference import FashionCLIPInference
from .services.vector_store import HybridStore
from .api.v2.search import router as search_router
from .api.v2.chat import router as chat_router
from .api.v2.vton import router as vton_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    print("Initializing services...")
    
    # 1. Initialize Inference Service (ONNX)
    inference_service = FashionCLIPInference()
    
    # 2. Initialize Vector Store (Pinecone + FAISS)
    vector_service = HybridStore()
    
    # 3. Load/Sync vectors from Pinecone
    # Note: This will be fast after the first index_data.py run
    vector_service.sync()
    
    # 4. Initialize Dynamic Batcher
    batcher = InferenceBatcher(inference_service, vector_service)
    await batcher.start()
    
    # Attach to app state for access in routes
    app.state.batcher = batcher
    app.state.vector_store = vector_service
    
    yield
    
    # Shutdown logic
    await batcher.stop()

app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static file serving for images
# This mounts 'data/Clothes_Dataset' at '/static/images'
# If search returns 'Blazer/img.jpg', it will be served at /static/images/Blazer/img.jpg
if os.path.exists(settings.IMAGE_DIR):
    app.mount("/static/images", StaticFiles(directory=settings.IMAGE_DIR), name="static")

# Mount VTON temp dir for serving generated images
vton_dir = "data/vton_temp"
if not os.path.exists(vton_dir):
    os.makedirs(vton_dir)
app.mount("/static/vton", StaticFiles(directory=vton_dir), name="vton_static")

# Include Routers
app.include_router(search_router, prefix=settings.API_V2_STR, tags=["search"])
app.include_router(chat_router, prefix=settings.API_V2_STR, tags=["chat"])
app.include_router(vton_router, prefix=settings.API_V2_STR, tags=["vton"])

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "Atelier AI Backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
