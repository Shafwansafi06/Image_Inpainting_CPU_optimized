#!/bin/bash
# Setup script for RePaintAI backend with security fixes and LaMa model

set -e

echo "🚀 Setting up RePaintAI Backend..."
echo ""

# Change to backend directory
cd "$(dirname "$0")/backend"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r app/requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p app/models
mkdir -p logs

# Create .env file if it doesn't exist
if [ ! -f "../.env" ]; then
    echo "⚙️  Creating .env file..."
    cp ../.env.example ../.env
    echo "⚠️  Please edit .env and add your API keys"
fi

# Download LaMa model
echo ""
echo "📥 Downloading LaMa model..."
echo "This may take a few minutes (~200MB)..."
echo ""

if [ -f "app/models/lama_fp32.onnx" ]; then
    echo "✓ LaMa model already exists"
else
    # Try Hugging Face Hub first (more reliable)
    if python3 download_lama_alternative.py; then
        echo "✓ LaMa model downloaded successfully"
    else
        echo "⚠️  Hugging Face download failed, trying direct download..."
        if python3 download_lama_model.py; then
            echo "✓ LaMa model downloaded successfully"
        else
            echo "❌ Failed to download LaMa model"
            echo "Please download manually from:"
            echo "https://huggingface.co/smartywu/big-lama/blob/main/lama_fp32.onnx"
            echo "Save it to: backend/app/models/lama_fp32.onnx"
        fi
    fi
fi

echo ""
echo "✅ Backend setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file and add your GEMINI_API_KEY (optional)"
echo "2. Start the backend:"
echo "   cd backend"
echo "   source .venv/bin/activate"
echo "   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "3. Or use the advanced API with SAM + Gemini:"
echo "   uvicorn app.main_advanced:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "🎨 Backend will be available at: http://localhost:8000"
echo "📖 API docs at: http://localhost:8000/docs"
