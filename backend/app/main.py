"""
FastAPI backend for RePaintAI
CPU-optimized image inpainting service
"""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import cv2
import numpy as np
import io
import time
import logging
from typing import Optional
from .inpaint_engine import (
    InpaintEngine, 
    resize_for_performance, 
    upscale_result
)
from .security_patches import (
    validate_upload,
    validate_image_dimensions,
    managed_image_processing,
    get_secure_cors_config,
    setup_logging
)

# Setup logging
logger = setup_logging()

# Initialize FastAPI app
app = FastAPI(
    title="RePaintAI API",
    description="CPU-optimized image inpainting and restoration",
    version="1.0.0"
)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Secure CORS middleware
cors_config = get_secure_cors_config()
app.add_middleware(CORSMiddleware, **cors_config)

logger.info("🚀 RePaintAI API initialized")

# Initialize inpainting engine
# LaMa model will be auto-detected if available
import os
ONNX_MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "lama_fp32.onnx")
if os.path.exists(ONNX_MODEL_PATH):
    logger.info(f"✓ LaMa model found at {ONNX_MODEL_PATH}")
else:
    logger.warning(f"⚠ LaMa model not found, will use OpenCV fallback")
    ONNX_MODEL_PATH = None

engine = InpaintEngine(onnx_model_path=ONNX_MODEL_PATH)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "RePaintAI",
        "status": "running",
        "version": "1.0.0",
        "algorithms": ["telea", "navier-stokes"],
        "onnx_available": engine.onnx_model is not None
    }

@app.post("/inpaint")
@limiter.limit("10/minute")
async def inpaint_image(
    request: Request,
    image: UploadFile = File(..., description="Original image to inpaint"),
    mask: UploadFile = File(..., description="Binary mask (white = region to inpaint)"),
    algorithm: str = Form("telea", description="Algorithm: telea, navier-stokes, or onnx"),
    radius: int = Form(5, description="Inpainting radius (3-10 recommended)"),
    enhance: bool = Form(True, description="Apply post-processing enhancement"),
    resize: bool = Form(True, description="Resize for faster processing")
):
    """
    Inpaint an image based on the provided mask
    
    - **image**: Original image file (PNG, JPG, etc.)
    - **mask**: Binary mask where white pixels indicate areas to inpaint
    - **algorithm**: Inpainting algorithm (telea, navier-stokes, onnx)
    - **radius**: Radius for inpainting (larger = more context, slower)
    - **enhance**: Apply automatic color/contrast enhancement
    - **resize**: Automatically resize large images for faster processing
    """
    try:
        # Validate uploads first
        await validate_upload(image)
        await validate_upload(mask)
        
        start_time = time.time()
        
        with managed_image_processing():
            # Read uploaded files
            image_bytes = await image.read()
            mask_bytes = await mask.read()
            
            # Decode images
            img_array = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            
            mask_array = np.frombuffer(mask_bytes, np.uint8)
            mask_img = cv2.imdecode(mask_array, cv2.IMREAD_GRAYSCALE)
            
            if img is None or mask_img is None:
                raise HTTPException(
                    status_code=400, 
                    detail="Invalid image or mask file"
                )
            
            # Validate dimensions
            validate_image_dimensions(img)
            validate_image_dimensions(mask_img)
        
            # Validate dimensions match
            if img.shape[:2] != mask_img.shape[:2]:
                # Resize mask to match image
                mask_img = cv2.resize(
                    mask_img, 
                    (img.shape[1], img.shape[0]), 
                    interpolation=cv2.INTER_NEAREST
                )
            
            # Optional: resize for performance
            original_size = None
            if resize:
                img, mask_img, original_size = resize_for_performance(
                    img, mask_img, max_dimension=1024
                )
            
            # Perform inpainting
            logger.info(f"Starting inpainting with {algorithm}, radius={radius}")
            result = engine.inpaint(
                image=img,
                mask=mask_img,
                algorithm=algorithm,
                radius=radius,
                enhance=enhance
            )
            
            # Upscale if resized
            if original_size and original_size != (img.shape[1], img.shape[0]):
                result = upscale_result(result, original_size)
            
            # Encode result as PNG
            success, buffer = cv2.imencode('.png', result)
            if not success:
                raise HTTPException(
                    status_code=500, 
                    detail="Failed to encode result image"
                )
            
            processing_time = time.time() - start_time
            logger.info(f"✓ Inpainting completed in {processing_time:.2f}s")
            
            # Clean up large objects
            del img, mask_img, result, img_array, mask_array, image_bytes, mask_bytes
            
            # Return image with metadata in headers
            return StreamingResponse(
                io.BytesIO(buffer.tobytes()),
                media_type="image/png",
                headers={
                    "X-Processing-Time": str(processing_time),
                    "X-Algorithm": algorithm,
                    "X-Original-Size": f"{original_size[0]}x{original_size[1]}" if original_size else "unchanged"
                }
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Inpainting failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Processing failed. Please try a smaller image or different settings."
        )

@app.post("/preview-mask")
@limiter.limit("20/minute")
async def preview_mask(
    request: Request,
    image: UploadFile = File(...),
    mask: UploadFile = File(...)
):
    """
    Preview the mask overlay on the original image
    Useful for debugging and visualization
    """
    try:
        # Validate uploads
        await validate_upload(image)
        await validate_upload(mask)
        
        # Read files
        image_bytes = await image.read()
        mask_bytes = await mask.read()
        
        img_array = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        
        mask_array = np.frombuffer(mask_bytes, np.uint8)
        mask_img = cv2.imdecode(mask_array, cv2.IMREAD_GRAYSCALE)
        
        if img is None or mask_img is None:
            raise HTTPException(status_code=400, detail="Invalid files")
        
        # Resize mask if needed
        if img.shape[:2] != mask_img.shape[:2]:
            mask_img = cv2.resize(
                mask_img, 
                (img.shape[1], img.shape[0]), 
                interpolation=cv2.INTER_NEAREST
            )
        
        # Create colored overlay (red for mask region)
        overlay = img.copy()
        overlay[mask_img > 127] = [0, 0, 255]  # Red in BGR
        
        # Blend with original
        preview = cv2.addWeighted(img, 0.6, overlay, 0.4, 0)
        
        # Encode
        success, buffer = cv2.imencode('.png', preview)
        if not success:
            raise HTTPException(status_code=500, detail="Encoding failed")
        
        return StreamingResponse(
            io.BytesIO(buffer.tobytes()),
            media_type="image/png"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/algorithms")
async def list_algorithms():
    """List available inpainting algorithms with descriptions"""
    return {
        "algorithms": [
            {
                "id": "telea",
                "name": "Telea (Fast)",
                "description": "Fast algorithm, good for small-medium regions",
                "best_for": "Objects, watermarks, scratches",
                "speed": "fast"
            },
            {
                "id": "navier-stokes",
                "name": "Navier-Stokes",
                "description": "Better texture preservation, slightly slower",
                "best_for": "Textured backgrounds, larger regions",
                "speed": "medium"
            },
            {
                "id": "onnx",
                "name": "AI Model (ONNX)",
                "description": "Deep learning based, highest quality",
                "best_for": "Complex textures, photo-realistic results",
                "speed": "slow",
                "available": engine.onnx_model is not None
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
