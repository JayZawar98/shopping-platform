import os
import numpy as np
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import openai
from ...core.config import settings

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    image_embedding: Optional[List[float]] = None
    image_attributes: Optional[dict] = None

class ProductItem(BaseModel):
    id: str
    name: str
    price: str
    image: str
    brand: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    products: Optional[List[ProductItem]] = []

@router.post("/chat", response_model=ChatResponse)
async def chat_stylist(request: Request, body: ChatRequest):
    try:
        # 1. Search for relevant products based on the message
        # We'll use the vector store's search capability
        # For text-to-image search, we'd need a text embedding, 
        # but for now we can use the existing image context or simple keyword matching
        
        context_items = []
        product_items = []
        
        # 2. Extract Semantic Intent using Azure OpenAI
        # This replaces the simple keyword matching with robust LLM parsing
        client = openai.AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_API_BASE
        )

        # Build context for the Intent Parser
        upl_category = body.image_attributes.get("category", "Unknown") if body.image_attributes else "Unknown"
        upl_color = body.image_attributes.get("color", "Unknown") if body.image_attributes else "Unknown"
        
        intent_prompt = f"""
        You are a search intent parser for a fashion app.
        
        User's Uploaded Image: {upl_color} {upl_category}
        User's Message: "{body.message}"
        
        Analyze the message and extract the search intent.
        - target_category: Specific item type user wants (e.g. T-Shirt, Dress, Pants). If they say "like this", use the Uploaded Image category.
        - target_color: Specific color user wants.
        - is_outfit_request: true if user wants a full look/outfit, false if they want similar items.
        
        Return JSON only:
        {{
            "target_category": "string or null",
            "target_color": "string or null",
            "is_outfit_request": boolean
        }}
        """

        intent_res = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
            messages=[{"role": "system", "content": intent_prompt}],
            temperature=0.1,
            response_format={ "type": "json_object" }
        )
        
        import json
        intent_data = json.loads(intent_res.choices[0].message.content)
        print(f"LLM Search Intent: {intent_data}")
        
        detected_category = intent_data.get("target_category")
        detected_color = intent_data.get("target_color")
        is_outfit_request = intent_data.get("is_outfit_request", False)
        
        query_emb = None
        
        if body.image_embedding:
            # If we have an image context, find items similar to THAT image
            query_emb = np.array([body.image_embedding]).astype('float32')
            
            # Semantic Steering
            inference_service = request.app.state.batcher.inference_service
            
            if detected_color:
                print(f"Steering search towards color: {detected_color}...")
                color_vec = inference_service.get_attribute_embedding("color", detected_color)
                if color_vec is not None:
                    query_emb = query_emb + (0.6 * color_vec)
            
            if detected_category:
                print(f"Steering search towards category: {detected_category}...")
                cat_vec = inference_service.get_attribute_embedding("category", detected_category)
                if cat_vec is not None:
                    query_emb = query_emb + (0.8 * cat_vec)
            
            # Renormalize
            if detected_color or detected_category:
                norm = np.linalg.norm(query_emb)
                if norm > 0:
                    query_emb = query_emb / norm
            
            # Search execution
            candidate_k = 50 if is_outfit_request else 20
            raw_results = request.app.state.vector_store.search(query_emb, k=candidate_k)
            
            if raw_results and raw_results[0]:
                candidates = raw_results[0]
                
                # Apply hard filtering/re-ranking
                # Use LLM detected category, or fallback to uploaded image category if NOT an outfit request
                # If outfit request, we DON'T enforce the category because we want variety
                target_category = detected_category
                if not target_category and not is_outfit_request and body.image_attributes:
                     target_category = body.image_attributes.get("category")

                if target_category and not is_outfit_request:
                    # Map category to dataset name (Indonesian)
                    target_dataset_cat = settings.CATEGORY_MAPPING.get(target_category, target_category).lower()
                    print(f"Strict search for category: {target_category} (mapped: {target_dataset_cat})")
                    
                    # Sort candidates by category match first
                    def get_rerank_score(res):
                        meta = res["metadata"]
                        meta_cat = str(meta.get("category", "")).lower()
                        meta_name = str(meta.get("name", "")).lower()
                        
                        score = res["score"]
                        
                        # Semantic Color Check - STRICT FILTER
                        if detected_color:
                            target_col = detected_color.lower()
                            item_color = str(meta.get("color", "unknown")).lower()
                            item_name = str(meta.get("name", "")).lower()
                            
                            # If the item is NOT roughly the target color, push it to the bottom or remove
                            # Logic: If target is "blue", accept "navy", "cyan", "blue"
                            # If target is "dark", accept "black", "navy", "dark grey"
                            
                            is_match = target_col in item_color or target_col in item_name
                            
                            if not is_match:
                                return -100.0 # Force reject
                            else:
                                score += 5.0 # High value match
                        
                        # Strong boost for folder name match
                        
                        # Strong boost for folder name match
                        if target_dataset_cat in meta_cat:
                            score += 5.0 
                        # Boost for keyword in name
                        if target_category.lower() in meta_name or target_dataset_cat in meta_name:
                            score += 3.0
                        return score
                        
                    candidates.sort(key=get_rerank_score, reverse=True)
                
                elif is_outfit_request:
                    # Logic for "Outfits": Diversity
                    diverse_candidates = []
                    seen_categories = set()
                    
                    for res in candidates:
                        meta = res["metadata"]
                        cat = str(meta.get("category", "Unknown"))
                        
                        if list(seen_categories).count(cat) < 2 and len(diverse_candidates) < 6:
                            diverse_candidates.append(res)
                            seen_categories.add(cat)
                    
                    candidates = diverse_candidates

                # Take top items after re-ranking/diversity logic
                for res in candidates[:6]:
                    meta = res["metadata"]
                    context_items.append(f"- {meta.get('name')} by {meta.get('brand')} (${meta.get('price')})")
                    
                    clean_path = meta.get("image_path", "").replace("/Clothes_Dataset/", "").lstrip("/")
                    product_items.append(ProductItem(
                        id=res["id"],
                        name=meta.get("name", "Unknown Item"),
                        price=str(meta.get("price", "0")),
                        image=clean_path,
                        brand=meta.get("brand", "Atelier")
                    ))

        # Prepare attribute summary if available
        attr_summary = ""
        if body.image_attributes:
            attrs = body.image_attributes
            attr_summary = f"The user has uploaded an image which our AI identifies as: {attrs.get('color', 'unknown color')} {attrs.get('pattern', '')} {attrs.get('category', 'item')} for {attrs.get('gender', 'anyone')}."
            print(f"Chat Context - Attributes: {attrs}")
        else:
            print("Chat Context - No attributes received")
        
        if body.image_embedding:
            print(f"Chat Context - Embedding received (len: {len(body.image_embedding)})")
        else:
            print("Chat Context - No embedding received")

        # 2. Call Azure OpenAI
        client = openai.AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_API_BASE
        )

        # Determine if we should acknowledge the image
        image_context_heading = "Uploaded Image Context:" if body.image_attributes else "No image uploaded yet."

        system_prompt = f"""You are an elite AI Fashion Stylist at 'Atelier AI'. 
Your tone is sophisticated and helpful. 
You provide expert fashion advice and recommend specific pieces from our collection.

CRITICAL INSTRUCTION: DO NOT use markdown formatting characters like double asterisks (**), italics (_), or hashtags (#) in your response. Write in elegant, clean plain text only.

{image_context_heading}
{attr_summary}

Search Results Context (items similar to user's style):
{chr(10).join(context_items) if context_items else "No specific items selected from our collection yet."}

Your goal: Help the user refine their style or find specific pieces. If they mention the 'uploaded image', refer to the details provided above. Be concise but evocative."""

        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": body.message}
            ],
            temperature=0.7
        )

        stylist_text = response.choices[0].message.content
        return ChatResponse(response=stylist_text, products=product_items)

    except Exception as e:
        print(f"Chat API Error: {e}")
        # Fallback response if OpenAI fails
        return ChatResponse(
            response="I'm delicately curating your request. My creative circuits are a bit busy, but I'd suggest looking at our latest Blazer collection!",
            products=[]
        )

import os # Ensure os is available for env check
