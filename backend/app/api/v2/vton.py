from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import os
import uuid
import shutil
import aiohttp
import asyncio
from gradio_client import Client, file

router = APIRouter()

# Directory for temporary VTON files
VTON_TEMP_DIR = "data/vton_temp"
os.makedirs(VTON_TEMP_DIR, exist_ok=True)

class VTONResponse(BaseModel):
    result_url: str
    message: str

def cleanup_file(path: str):
    """Background task to remove temp file after some time or immediate use"""
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        print(f"Error cleaning up file {path}: {e}")

async def download_image(url: str, save_path: str):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status != 200:
                raise HTTPException(status_code=400, detail="Failed to download product image")
            with open(save_path, 'wb') as f:
                f.write(await response.read())

@router.post("/try-on", response_model=VTONResponse)
async def virtual_try_on(
    user_image: UploadFile = File(...),
    product_image_url: str = Form(...),
    description: str = Form("A person wearing this cloth"),
    category: str = Form("upper_body"), # upper_body, lower_body, dresses
):
    """
    Proxies the IDM-VTON Hugging Face Space for Virtual Try-On.
    """
    
    # generate unique IDs for temp files
    session_id = str(uuid.uuid4())
    user_img_path = os.path.join(VTON_TEMP_DIR, f"{session_id}_user.jpg")
    product_img_path = os.path.join(VTON_TEMP_DIR, f"{session_id}_product.jpg")
    
    try:
        # 1. Save User Image
        with open(user_img_path, "wb") as buffer:
            shutil.copyfileobj(user_image.file, buffer)
            
        # 2. Download Product Image
        await download_image(product_image_url, product_img_path)
        
        # 3. Call Hugging Face Space via Gradio Client
        print(f"Calling IDM-VTON for session {session_id}...")
        
        # Initialize Client (yisol/IDM-VTON)
        # We assume this call is relatively fast setup, inference takes time
        client = Client("yisol/IDM-VTON")
        
        # The API signature for IDM-VTON /tryon usually takes:
        # dict(background, layers, composite), garm_img, garment_des, is_checked, is_checked_crop, denoise_steps, seed
        
        # Prepare input dict for 'Imageeditor'
        # Based on API analysis, it expects a dict with 'background', 'layers', 'composite'
        input_dict = {
            "background": file(user_img_path),
            "layers": [],
            "composite": None
        }
        
        # Run Inference
        # Note: This is a synchronous call by default in the client, but successful via threadpool in FastAPI usually.
        # For heavy load, we might want to offload to a worker, but for MVP this is fine.
        result = client.predict(
            input_dict, # dict 
            file(product_img_path), # garm_img
            description, # garment_des
            True, # is_checked (Use auto-masking hint)
            False, # is_checked_crop
            30, # denoise_steps
            42, # seed
            api_name="/tryon"
        )
        
        # Result is typically a tuple (output_image_path, masked_image_path)
        # or just output path depending on exact version. 
        # API info said: (output, masked_image_output)
        
        output_path = result[0]
        
        if not output_path or not os.path.exists(output_path):
            raise HTTPException(status_code=500, detail="VTON generated no output")
            
        # 4. Move result to a publicly accessible static folder/URL or return as base64
        # ideally we serve it. For now, let's keep it in vton_temp and serve via static mount if exists, 
        # or just read and return base64? 
        # Since we have a static mount at /static usually, let's assume we can serve from there.
        # For safety/simplicity in this MVP: We'll read the file and return a local URL if we have static serving set up,
        # OR we can just return the temp path and ensure our 'data' folder is served.
        
        # Let's verify existing static setup. 
        # app/main.py usually mounts 'data' or similar. 
        # If not, we might need to return base64 or add mount.
        
        # Checking project structure... we have 'data' folder.
        # Let's save final result in VTON_TEMP_DIR which is inside 'data'.
        
        final_filename = f"{session_id}_result.webp"
        final_path = os.path.join(VTON_TEMP_DIR, final_filename)
        shutil.copy(output_path, final_path)
        
        # Construct relative URL (assuming /static points to data, or we configure it)
        # We will check main.py next to ensure static files are served.
        # For now, return the relative path.
        result_url = f"/static/vton/{final_filename}"
        
        # Clean up input files
        os.remove(user_img_path)
        os.remove(product_img_path)
        
        return VTONResponse(
            result_url=result_url,
            message="Experience generated successfully"
        )

    except Exception as e:
        print(f"VTON Error: {str(e)}")
        # Cleanup on error
        if os.path.exists(user_img_path): os.remove(user_img_path)
        if os.path.exists(product_img_path): os.remove(product_img_path)
        raise HTTPException(status_code=500, detail=f"Virtual Try-On Failed: {str(e)}")
