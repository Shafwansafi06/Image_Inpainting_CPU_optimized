#!/usr/bin/env python3
"""
Download LaMa ONNX model from Hugging Face
"""
import os
import sys
from pathlib import Path
import requests
from tqdm import tqdm

def download_file(url: str, destination: str):
    """Download file with progress bar"""
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    
    with open(destination, 'wb') as f, tqdm(
        desc=os.path.basename(destination),
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as pbar:
        for data in response.iter_content(chunk_size=1024):
            size = f.write(data)
            pbar.update(size)
    
    print(f"✓ Downloaded: {destination}")

def main():
    """Download LaMa model"""
    # Model directory
    models_dir = Path(__file__).parent / "app" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    
    model_path = models_dir / "lama_fp32.onnx"
    
    if model_path.exists():
        print(f"✓ LaMa model already exists at {model_path}")
        overwrite = input("Do you want to re-download? (y/N): ").lower()
        if overwrite != 'y':
            return
    
    print("📥 Downloading LaMa ONNX model from Hugging Face...")
    print("Source: https://huggingface.co/smartywu/big-lama")
    
    # LaMa model URL (ONNX format, optimized for CPU)
    model_url = "https://huggingface.co/smartywu/big-lama/resolve/main/lama_fp32.onnx"
    
    try:
        download_file(model_url, str(model_path))
        
        # Verify file size (should be ~200MB)
        file_size_mb = model_path.stat().st_size / (1024 * 1024)
        print(f"✓ Model downloaded: {file_size_mb:.1f} MB")
        
        if file_size_mb < 100:
            print("⚠ Warning: File seems too small, download may have failed")
            return
        
        print("\n✅ LaMa model successfully downloaded!")
        print(f"Location: {model_path}")
        print("\nYou can now use LaMa for high-quality inpainting.")
        print("The API will automatically detect and use this model.")
        
    except Exception as e:
        print(f"❌ Error downloading model: {e}")
        print("\nAlternative download methods:")
        print("1. Manual download from: https://huggingface.co/smartywu/big-lama")
        print(f"2. Save to: {model_path}")
        print("\nOr use the Hugging Face Hub:")
        print("   pip install huggingface-hub")
        print("   python download_lama_hf.py")
        sys.exit(1)

if __name__ == "__main__":
    main()
