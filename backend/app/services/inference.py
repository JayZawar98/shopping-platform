import onnxruntime as ort
import numpy as np
from PIL import Image
from typing import List, Union, Dict, Any
import torch
from transformers import AutoProcessor
from ..core.config import settings

class FashionCLIPInference:
    def __init__(self):
        print(f"Initializing ONNX Session with {settings.ONNX_MODEL_PATH}...")
        self.processor = AutoProcessor.from_pretrained(settings.MODEL_ID)
        
        # Optimize for CPU performance
        sess_options = ort.SessionOptions()
        sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        
        self.session = ort.InferenceSession(
            settings.ONNX_MODEL_PATH,
            sess_options,
            providers=['CPUExecutionProvider']
        )
        self.input_name = self.session.get_inputs()[0].name
        
        # Initialize Text Model for Logic/Classification (Zero-Shot)
        # Using PyTorch model since ONNX export had issues and for static attributes it's fine
        from transformers import CLIPTextModelWithProjection, AutoTokenizer
        print(f"Initializing Text Model {settings.MODEL_ID} for Zero-Shot Classification...")
        self.text_model = CLIPTextModelWithProjection.from_pretrained(settings.MODEL_ID)
        self.tokenizer = AutoTokenizer.from_pretrained(settings.MODEL_ID)
        
        # Pre-compute Attribute Embeddings
        self.attribute_embeddings = {
            "category": self._encode_text(settings.FASHION_CATEGORIES),
            "gender": self._encode_text(settings.FASHION_GENDERS),
            "pattern": self._encode_text(settings.FASHION_PATTERNS),
            "color": self._encode_text(settings.FASHION_COLORS)
        }
        print("Attribute embeddings pre-computed.")

    def _encode_text(self, labels: List[str]) -> np.ndarray:
        inputs = self.tokenizer(labels, padding=True, return_tensors="pt")
        with torch.no_grad():
            outputs = self.text_model(**inputs)
        embeddings = outputs.text_embeds
        embeddings = embeddings / embeddings.norm(p=2, dim=-1, keepdim=True)
        return embeddings.numpy()

    def preprocess(self, images: List[Image.Image]) -> np.ndarray:
        inputs = self.processor(images=images, return_tensors="np")
        return inputs['pixel_values'].astype(np.float32)

    def embed_batch(self, images: List[Image.Image]) -> np.ndarray:
        pixel_values = self.preprocess(images)
        outputs = self.session.run(None, {self.input_name: pixel_values})
        
        # FashionCLIP vision model output (projection)
        embeddings = outputs[0]
        
        # Normalize embeddings
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        return embeddings / (norms + 1e-10)

    def classify_attributes_batch(self, image_embeddings: np.ndarray) -> List[Dict[str, Any]]:
        """
        Classify a batch of image embeddings against pre-computed attributes.
        Returns a list of dicts: [{"category": "Dress", "gender": "Women", ...}, ...]
        """
        batch_results = []
        
        for i in range(len(image_embeddings)):
            emb = image_embeddings[i] # (D,)
            res = {}
            
            # Dot product with all attribute groups
            for attr_name, text_embs in self.attribute_embeddings.items():
                # text_embs shape: (N_labels, D)
                scores = np.dot(text_embs, emb)
                best_idx = np.argmax(scores)
                
                # Get label from config
                if attr_name == "category":
                    label = settings.FASHION_CATEGORIES[best_idx]
                elif attr_name == "gender":
                    label = settings.FASHION_GENDERS[best_idx]
                elif attr_name == "pattern":
                    label = settings.FASHION_PATTERNS[best_idx]
                elif attr_name == "color":
                    label = settings.FASHION_COLORS[best_idx]
                else:
                    label = "Unknown"
                    
                res[attr_name] = label
                res[f"{attr_name}_score"] = float(scores[best_idx])
            
            batch_results.append(res)
            
        return batch_results

    def get_attribute_embedding(self, attribute_type: str, value: str) -> np.ndarray:
        """
        Retrieve the pre-computed text embedding for a specific attribute value.
        e.g. attribute_type="color", value="Red"
        """
        if attribute_type not in self.attribute_embeddings:
            return None
            
        # Find index of value in settings list
        if attribute_type == "category":
            source_list = settings.FASHION_CATEGORIES
        elif attribute_type == "gender":
            source_list = settings.FASHION_GENDERS
        elif attribute_type == "pattern":
            source_list = settings.FASHION_PATTERNS
        elif attribute_type == "color":
            source_list = settings.FASHION_COLORS
        else:
            return None
            
        try:
            idx = source_list.index(value)
            return self.attribute_embeddings[attribute_type][idx]
        except ValueError:
            return None
