#!/bin/bash
# Download SAM model checkpoint

echo "🔽 Downloading SAM ViT-B model..."
echo "This may take a few minutes (375MB download)..."

cd app/models/

# Remove corrupted file if exists
if [ -f "sam_vit_b.pth" ]; then
    echo "Removing existing file..."
    rm sam_vit_b.pth
fi

# Download from official source
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth -O sam_vit_b.pth

if [ $? -eq 0 ]; then
    echo "✓ SAM model downloaded successfully!"
    ls -lh sam_vit_b.pth
else
    echo "❌ Download failed. Please check your internet connection."
    exit 1
fi
