#!/usr/bin/env python3
"""
Alternative: Download LaMa model using Hugging Face Hub
This is more reliable for large files
"""
import os
from pathlib import Path

try:
    from huggingface_hub import hf_hub_download
except ImportError:
    print("❌ huggingface-hub not installed")
    print("Install it with: pip install huggingface-hub")
    exit(1)

def main():
    """Download LaMa model from Hugging Face Hub"""
    
    # Model directory
    models_dir = Path(__file__).parent / "app" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    
    model_path = models_dir / "lama_fp32.onnx"
    
    if model_path.exists():
        print(f"✓ LaMa model already exists at {model_path}")
        overwrite = input("Do you want to re-download? (y/N): ").lower()
        if overwrite != 'y':
            return
    
    print("📥 Downloading LaMa ONNX model from Hugging Face Hub...")
    print("Repository: smartywu/big-lama")
    print("This may take a few minutes (~200MB)...\n")
    
    try:
        # Download from Hugging Face Hub
        downloaded_path = hf_hub_download(
            repo_id="smartywu/big-lama",
            filename="lama_fp32.onnx",
            cache_dir=str(models_dir.parent / "models_cache"),
            resume_download=True
        )
        
        print(f"\n✓ Downloaded to cache: {downloaded_path}")
        
        # Copy to models directory
        import shutil
        shutil.copy2(downloaded_path, model_path)
        
        # Verify
        file_size_mb = model_path.stat().st_size / (1024 * 1024)
        print(f"✓ Copied to: {model_path}")
        print(f"✓ Model size: {file_size_mb:.1f} MB")
        
        print("\n✅ LaMa model successfully installed!")
        print("\nThe model will be automatically used for high-quality inpainting.")
        print("Restart your backend server to load the model.")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check your internet connection")
        print("2. Try the manual download method:")
        print("   python download_lama_model.py")
        print("3. Or download directly from:")
        print("   https://huggingface.co/smartywu/big-lama/blob/main/lama_fp32.onnx")
        exit(1)

if __name__ == "__main__":
    main()
