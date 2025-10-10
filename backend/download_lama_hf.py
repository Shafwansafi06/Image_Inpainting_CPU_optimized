#!/usr/bin/env python3
"""
Download LaMa model from HuggingFace and set up for inference
"""
import os
import sys
import subprocess

def install_dependencies():
    """Install required packages"""
    print("📦 Installing HuggingFace dependencies...")
    packages = [
        "huggingface_hub",
        "diffusers",
        "transformers",
        "accelerate"
    ]
    
    for package in packages:
        subprocess.run([sys.executable, "-m", "pip", "install", package], check=True)
    
    print("✓ Dependencies installed")

def download_lama_model():
    """Download LaMa model from HuggingFace"""
    try:
        from huggingface_hub import hf_hub_download
        
        print("\n🔽 Downloading LaMa ONNX model from HuggingFace...")
        
        # Download LaMa ONNX model
        model_path = hf_hub_download(
            repo_id="smartywu/big-lama",
            filename="big-lama.onnx",
            cache_dir="./models_cache"
        )
        
        print(f"✓ Model downloaded to: {model_path}")
        
        # Copy to our models directory
        import shutil
        target_path = "app/models/lama_fp32.onnx"
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        
        print(f"📋 Copying model to {target_path}...")
        shutil.copy(model_path, target_path)
        
        print(f"✓ LaMa model ready at {target_path}")
        return target_path
        
    except Exception as e:
        print(f"❌ Error downloading model: {e}")
        print("\nAlternative: You can manually download from:")
        print("https://huggingface.co/smartywu/big-lama")
        return None

def verify_model():
    """Verify the model can be loaded"""
    try:
        import onnxruntime as ort
        model_path = "app/models/lama_fp32.onnx"
        
        if not os.path.exists(model_path):
            print(f"❌ Model not found at {model_path}")
            return False
        
        print(f"\n🔍 Verifying model at {model_path}...")
        session = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])
        
        print("✓ Model loaded successfully!")
        print(f"  Input: {session.get_inputs()[0].name} - {session.get_inputs()[0].shape}")
        print(f"  Output: {session.get_outputs()[0].name} - {session.get_outputs()[0].shape}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model verification failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("LaMa Model Setup for RePaintAI")
    print("=" * 60)
    
    # Install dependencies
    install_dependencies()
    
    # Download model
    model_path = download_lama_model()
    
    if model_path:
        # Verify model
        if verify_model():
            print("\n" + "=" * 60)
            print("✅ LaMa model setup complete!")
            print("=" * 60)
            print("\nYou can now run the advanced app:")
            print("  cd backend")
            print("  source .venv/bin/activate")
            print("  uvicorn app.main_advanced:app --host 0.0.0.0 --port 8000 --reload")
        else:
            print("\n⚠️  Model downloaded but verification failed")
            print("The app will fall back to OpenCV inpainting")
    else:
        print("\n⚠️  Could not download model")
        print("The app will fall back to OpenCV inpainting")
