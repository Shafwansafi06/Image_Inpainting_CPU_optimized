#!/bin/bash

# Download LaMa ONNX Model Script
echo "🎨 Downloading LaMa ONNX Model..."
echo "=================================="

# Create models directory
mkdir -p backend/app/models
cd backend/app/models

# Try to download LaMa ONNX from Hugging Face or other sources
echo ""
echo "Attempting to download LaMa ONNX model..."

# Option 1: Try Hugging Face
if command -v wget &> /dev/null; then
    echo "Using wget to download..."
    wget -O lama_fp32.onnx "https://huggingface.co/smartywu/big-lama/resolve/main/big-lama.onnx" 2>&1 | grep -v "^--"
    
    if [ $? -eq 0 ] && [ -f "lama_fp32.onnx" ]; then
        echo "✓ LaMa ONNX model downloaded successfully"
        ls -lh lama_fp32.onnx
    else
        echo "⚠ Download failed or file not found"
        rm -f lama_fp32.onnx
    fi
else
    echo "✗ wget not found. Please install wget or download manually."
fi

# Check if model exists
if [ ! -f "lama_fp32.onnx" ]; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "⚠ LaMa ONNX model not available"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Don't worry! The system will use OpenCV Telea as fallback."
    echo ""
    echo "To get better quality with LaMa:"
    echo "1. Download from: https://huggingface.co/smartywu/big-lama"
    echo "2. Or convert from PyTorch (see ADVANCED_SETUP.md)"
    echo "3. Place as: backend/app/models/lama_fp32.onnx"
    echo ""
fi

cd ../../..
echo ""
echo "✓ Setup complete!"
