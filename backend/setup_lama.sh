#!/bin/bash
# Setup official LaMa model for RePaintAI

set -e

echo "🦙 Setting up official LaMa model..."
echo "===================================="

# Create models directory if it doesn't exist
mkdir -p app/models/lama

# Download the big-lama model from HuggingFace
echo "📥 Downloading big-lama model from HuggingFace..."
cd app/models/lama

if [ ! -f "big-lama.zip" ]; then
    curl -LJO https://huggingface.co/smartywu/big-lama/resolve/main/big-lama.zip
    echo "✓ Downloaded big-lama.zip"
else
    echo "✓ big-lama.zip already exists"
fi

# Unzip the model
if [ ! -d "big-lama" ]; then
    echo "📦 Extracting model..."
    unzip -q big-lama.zip
    echo "✓ Model extracted"
else
    echo "✓ big-lama directory already exists"
fi

cd ../../..

echo ""
echo "✅ LaMa model setup complete!"
echo ""
echo "Model location: backend/app/models/lama/big-lama/"
echo ""
echo "Next steps:"
echo "1. Install LaMa dependencies: pip install omegaconf albumentations hydra-core"
echo "2. The backend will automatically use the PyTorch LaMa model"
echo ""
