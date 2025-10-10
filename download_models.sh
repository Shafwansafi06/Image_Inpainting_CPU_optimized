#!/bin/bash

# RePaintAI Model Download Script
# Downloads SAM and prepares for LaMa ONNX

echo "🤖 RePaintAI Model Download Script"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Create models directory
echo -e "${BLUE}📁 Creating models directory...${NC}"
mkdir -p backend/app/models
cd backend/app/models

# Download SAM model
echo ""
echo -e "${BLUE}🎯 Downloading SAM (Segment Anything Model)...${NC}"
echo "Model: ViT-B (~375MB)"
echo ""

if [ -f "sam_vit_b.pth" ]; then
    echo -e "${YELLOW}⚠ SAM model already exists, skipping download${NC}"
else
    echo "Downloading from Facebook Research..."
    wget -O sam_vit_b.pth https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ SAM model downloaded successfully${NC}"
    else
        echo -e "${RED}✗ Failed to download SAM model${NC}"
        echo "Please download manually from:"
        echo "https://github.com/facebookresearch/segment-anything#model-checkpoints"
    fi
fi

# LaMa model instructions
echo ""
echo -e "${BLUE}🎨 LaMa Model Setup${NC}"
echo "=================================="
echo ""
echo "LaMa requires conversion from PyTorch to ONNX."
echo ""
echo -e "${YELLOW}Option 1: Use existing ONNX model${NC}"
echo "If you have a pre-converted LaMa ONNX model, place it here:"
echo "  backend/app/models/lama_fp32.onnx"
echo ""
echo -e "${YELLOW}Option 2: Convert from PyTorch${NC}"
echo "Follow the guide in ADVANCED_SETUP.md"
echo ""
echo -e "${YELLOW}Option 3: Skip LaMa (use OpenCV fallback)${NC}"
echo "The system will automatically use OpenCV Telea if LaMa is unavailable"
echo ""

# Gemini API key reminder
echo ""
echo -e "${BLUE}🔑 Gemini API Key${NC}"
echo "=================================="
echo ""
echo "Don't forget to set your Gemini API key:"
echo ""
echo "1. Get key from: https://makersuite.google.com/app/apikey"
echo "2. Set environment variable:"
echo "   export GEMINI_API_KEY='your_key_here'"
echo ""
echo "Or create backend/.env file:"
echo "   GEMINI_API_KEY=your_key_here"
echo ""

# Summary
echo ""
echo -e "${GREEN}📊 Download Summary${NC}"
echo "=================================="
echo ""

if [ -f "sam_vit_b.pth" ]; then
    SAM_SIZE=$(du -h sam_vit_b.pth | cut -f1)
    echo -e "${GREEN}✓${NC} SAM ViT-B: ${SAM_SIZE}"
else
    echo -e "${RED}✗${NC} SAM ViT-B: Not downloaded"
fi

if [ -f "lama_fp32.onnx" ]; then
    LAMA_SIZE=$(du -h lama_fp32.onnx | cut -f1)
    echo -e "${GREEN}✓${NC} LaMa ONNX: ${LAMA_SIZE}"
else
    echo -e "${YELLOW}⚠${NC} LaMa ONNX: Not found (will use OpenCV fallback)"
fi

if [ ! -z "$GEMINI_API_KEY" ]; then
    echo -e "${GREEN}✓${NC} Gemini API Key: Configured"
else
    echo -e "${YELLOW}⚠${NC} Gemini API Key: Not set"
fi

echo ""
echo -e "${GREEN}🎉 Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Set Gemini API key (if not done)"
echo "2. Install Python dependencies: pip install -r backend/app/requirements.txt"
echo "3. Start backend: uvicorn app.main_advanced:app --reload"
echo ""
echo "For detailed setup instructions, see ADVANCED_SETUP.md"
echo ""
