import torch
import os
from transformers import CLIPVisionModelWithProjection, AutoProcessor
from pathlib import Path

def export_fashion_clip_onnx(output_path="backend/app/models/fashion_clip_vision.onnx"):
    model_id = "patrickjohncyh/fashion-clip"
    print(f"Loading {model_id}...")
    
    model = CLIPVisionModelWithProjection.from_pretrained(model_id)
    processor = AutoProcessor.from_pretrained(model_id)
    model.eval()
    
    # Ensure clean state
    out_path = Path(output_path)
    if out_path.exists(): out_path.unlink()
    data_path = out_path.with_suffix('.onnx.data')
    if data_path.exists(): data_path.unlink()
    
    os.makedirs(out_path.parent, exist_ok=True)
    
    dummy_input = torch.randn(1, 3, 224, 224)
    
    print(f"Exporting to {output_path}...")
    
    # Export with standard settings
    with torch.no_grad():
        torch.onnx.export(
            model,
            dummy_input,
            str(out_path),
            export_params=True,
            opset_version=12,
            do_constant_folding=True,
            input_names=['pixel_values'],
            output_names=['image_embeds'],
            dynamic_axes={
                'pixel_values': {0: 'batch_size'},
                'image_embeds': {0: 'batch_size'}
            }
        )
    
    if out_path.exists():
        size_mb = out_path.stat().st_size / (1024 * 1024)
        print(f"Export complete! File size: {size_mb:.2f} MB")
        if size_mb < 50:
            print("WARNING: File size looks too small. Checking for external data...")
            if data_path.exists():
                print(f"Found external data: {data_path.name}")
    else:
        print("Export failed: File not found.")

if __name__ == "__main__":
    export_fashion_clip_onnx()
