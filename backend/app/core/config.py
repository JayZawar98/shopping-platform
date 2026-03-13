from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    # API Settings
    PROJECT_NAME: str = "Atelier AI - Image Search"
    API_V2_STR: str = "/api/v2"
    
    # Model Settings
    MODEL_ID: str = "patrickjohncyh/fashion-clip"
    ONNX_MODEL_PATH: str = "backend/app/models/fashion_clip_vision.onnx"
    EMBEDDING_DIM: int = 512
    
    # Vector DB Settings
    PINECONE_API_KEY: str = ""
    PINECONE_INDEX_NAME: str = "fashion-search"
    PINECONE_ENVIRONMENT: str = "us-east-1" # Usually inferred now
    PINECONE_NAMESPACE: str = "fashion"
    
    # Local Cache
    USE_LOCAL_FAISS: bool = True
    FAISS_INDEX_PATH: str = "data/faiss_index_fashion.bin"
    
    # Batcher Settings
    MAX_BATCH_SIZE: int = 32
    MAX_WAIT_TIME: float = 0.05 # 50ms
    
    # Search Re-ranking Settings
    SEARCH_CANDIDATE_POOL_SIZE: int = 50
    
    # Classification Labels for Zero-Shot
    # used for CLIP text embedding generation
    FASHION_CATEGORIES: list = [
        "Dress", "Button-Down Shirt", "T-Shirt", "Top", "Pants", "Jeans", "Shorts", 
        "Skirt", "Jacket", "Coat", "Blazer", "Sweater", "Hoodie", 
        "Suit", "Swimwear"
    ]
    
    # Mapping English detected labels -> Indonesian dataset folder names
    CATEGORY_MAPPING: dict = {
        "T-Shirt": "Kaos",
        "Button-Down Shirt": "Kemeja", 
        "Pants": "Celana_Panjang",
        "Jeans": "Jeans",
        "Shorts": "Celana_Pendek",
        "Dress": "Gaun",
        "Skirt": "Rok",
        "Jacket": "Jaket",
        "Coat": "Mantel",
        "Blazer": "Blazer",
        "Sweater": "Sweter",
        "Hoodie": "Hoodie",
        "Suit": "Jas",
        "Swimwear": "Pakaian Renang",
        "Top": "Kaos" # Fallback
    }
    FASHION_GENDERS: list = ["Men", "Women", "Unisex"]
    FASHION_PATTERNS: list = ["Solid", "Striped", "Polka Dot", "Floral", "Checkered", "Paisley", "Graphic", "Animal Print"]
    FASHION_COLORS: list = ["Red", "Blue", "Green", "Yellow", "Black", "White", "Grey", "Pink", "Purple", "Orange", "Brown", "Beige"]
    
    # Asset Settings
    DATA_DIR: str = "data"
    IMAGE_DIR: str = "data/Clothes_Dataset"
    
    # Azure OpenAI Settings
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_API_BASE: str = ""
    AZURE_OPENAI_DEPLOYMENT_NAME: str = "gpt-5-chat"
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
