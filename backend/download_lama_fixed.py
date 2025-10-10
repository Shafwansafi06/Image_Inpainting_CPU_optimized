#!/usr/bin/env python3
"""
Download and convert LaMa model to ONNX format
Or download pre-converted version from alternative source
"""
import os
import sys
from pathlib import Path
import requests
from tqdm import tqdm

def download_file_with_progress(url: str, destination: str):
    """Download file with progress bar"""
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    
    with open(destination, 'wb') as f, tqdm(
        desc=os.path.basename(destination),
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as pbar:
        for data in response.iter_content(chunk_size=8192):
            size = f.write(data)
            pbar.update(size)
    
    print(f"✓ Downloaded: {destination}")

def main():
    """Download LaMa ONNX model from working source"""
    models_dir = Path(__file__).parent / "app" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    
    model_path = models_dir / "lama_fp32.onnx"
    
    print("📥 Downloading LaMa ONNX model...")
    print("This model provides state-of-the-art inpainting quality")
    print()
    
    # Try different sources
    sources = [
        {
            "name": "Alternative HuggingFace (enesmsahin/Simple-LaMa-Inpainting)",
            "url": "https://huggingface.co/enesmsahin/Simple-LaMa-Inpainting/resolve/main/lama.onnx",
            "rename": True
        },
        {
            "name": "GitHub Release (advimman/lama)",
            "url": "https://github.com/advimman/lama/releases/download/v1.0/lama.onnx",
            "rename": True
        }
    ]
    
    for source in sources:
        print(f"\n🔍 Trying: {source['name']}")
        try:
            if source.get("rename"):
                temp_path = models_dir / "temp_lama.onnx"
                download_file_with_progress(source["url"], str(temp_path))
                temp_path.rename(model_path)
            else:
                download_file_with_progress(source["url"], str(model_path))
            
            # Verify file size
            file_size_mb = model_path.stat().st_size / (1024 * 1024)
            print(f"\n✓ Model downloaded: {file_size_mb:.1f} MB")
            
            if file_size_mb < 10:
                print("⚠ Warning: File seems too small")
                model_path.unlink()
                continue
            
            print("\n✅ LaMa model successfully downloaded!")
            print(f"Location: {model_path}")
            print("\nRestart your backend to use the model.")
            return True
            
        except Exception as e:
            print(f"❌ Failed: {e}")
            if model_path.exists():
                model_path.unlink()
            continue
    
    # All sources failed
    print("\n" + "=" * 60)
    print("❌ Could not download LaMa model from any source")
    print("=" * 60)
    print("\n📝 Manual Instructions:")
    print("\nOption 1: Use OpenCV algorithms (works without LaMa)")
    print("  - Your backend will fallback to Telea/Navier-Stokes")
    print("  - Good quality for most use cases")
    print()
    print("Option 2: Download manually")
    print("  1. Visit: https://huggingface.co/enesmsahin/Simple-LaMa-Inpainting")
    print("  2. Download: lama.onnx")
    print(f"  3. Save to: {model_path}")
    print(f"  4. Rename to: lama_fp32.onnx")
    print()
    print("Option 3: Convert PyTorch model yourself")
    print("  1. Clone: https://github.com/advimman/lama")
    print("  2. Follow their conversion guide")
    print()
    
    return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
