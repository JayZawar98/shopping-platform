from fastapi import APIRouter, UploadFile, File, Request, HTTPException
from ...models.request import SearchResponse, SearchResult
from typing import List

router = APIRouter()

@router.post("/search", response_model=SearchResponse)
async def search_style(
    request: Request,
    file: UploadFile = File(...),
    k: int = 12
):
    try:
        # Read image bytes
        image_bytes = await file.read()
        
        # Delegate to the batcher (initialized in main.py)
        # The batcher handles inference and vector search
        # Use a larger pool for re-ranking
        from ...core.config import settings
        candidate_k = max(k, settings.SEARCH_CANDIDATE_POOL_SIZE)
        
        # Batcher returns tuple: (raw_results, detected_attributes, query_embedding)
        raw_results, attributes, query_embedding = await request.app.state.batcher.process(image_bytes, k=candidate_k)
        
        # --- Multi-Stage Re-ranking ---
        # Priority: Type > Gender > Color > Pattern
        
        reranked_results = []
        for res in raw_results:
            meta = res["metadata"]
            score = res["score"]
            boost = 0.0
            
            # 1. Apparel Type Match (highest priority)
            res_cat = str(meta.get("category", "")).lower()
            det_cat = attributes.get("category", "")
            
            # Map English detection to Indonesian metadata if needed
            mapped_cat = settings.CATEGORY_MAPPING.get(det_cat, det_cat)
            
            # Check matches (case-insensitive)
            det_cat_lower = det_cat.lower()
            mapped_cat_lower = mapped_cat.lower()
            
            if (det_cat_lower and det_cat_lower in res_cat) or \
               (mapped_cat_lower and mapped_cat_lower in res_cat):
                boost += 0.5
            elif (det_cat_lower in str(meta.get("name", "")).lower()) or \
                 (mapped_cat_lower in str(meta.get("name", "")).lower()): # Fallback to name
                boost += 0.4
                
            # 2. Gender Match
            res_name = str(meta.get("name", "")).lower()
            det_gender = attributes.get("gender", "").lower()
            if det_gender and det_gender != "unisex":
                if det_gender in res_name or det_gender in res_cat:
                    boost += 0.3
            elif det_gender == "unisex":
                boost += 0.1 # Slight boost for flexibility
                
            # 3. Color Match
            res_color = str(meta.get("color", "")).lower()
            det_color = attributes.get("color", "").lower()
            if det_color and det_color in res_color:
                boost += 0.4
            elif det_color in res_name: # Fallback to name
                boost += 0.3
                
            # 4. Pattern Match (lowest priority but requested)
            det_pattern = attributes.get("pattern", "").lower()
            if det_pattern and det_pattern != "solid": # specific patterns matter more
                if det_pattern in res_name or det_pattern in str(meta.get("description", "")).lower():
                    boost += 0.1
            
            # Update score
            res["score"] = score + boost
            res["debug_attributes"] = attributes # Pass debug info if needed
            reranked_results.append(res)
            
        # Sort by new score
        reranked_results.sort(key=lambda x: x["score"], reverse=True)
        
        # Slice to requested k
        final_results = reranked_results[:k]
        
        # Map to response model
        results = []
        for res in final_results:
            orig_path = res["metadata"].get("image_path", "")
            # Clean path to match static mount
            clean_path = orig_path.replace("/Clothes_Dataset/", "").lstrip("/")
            
            results.append(SearchResult(
                id=res["id"],
                name=res["metadata"].get("name"),
                price=str(res["metadata"].get("price", "0")),
                image_path=clean_path,
                score=res["score"],
                metadata=res["metadata"]
            ))
            
        print(f"Search API - Sending detected attributes: {attributes}")
        print(f"Search API - Sending query embedding (len: {len(query_embedding)})")
        
        return SearchResponse(
            results=results,
            query_embedding=query_embedding,
            detected_attributes=attributes
        )
        
    except Exception as e:
        print(f"Search API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
