"""
Advanced FastAPI backend with SAM, Gemini, and LaMa integration
"""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import io
import time
from typing import Optional, List
import json
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '..', '.env'))

from .sam_segmentation import SAMSegmenter, expand_mask, combine_masks
from .gemini_intelligence import GeminiMaskIntelligence, create_mask_from_instructions
# Try to use ONNX LaMa, fall back to simple implementation
try:
    from .lama_inpainting import LaMaInpainter, poisson_blend, enhance_result
    print("Using ONNX LaMa implementation")
except Exception as e:
    print(f"ONNX LaMa not available ({e}), using simple implementation")
    from .lama_inpainting_simple import LaMaInpainter, poisson_blend, enhance_result
from .inpaint_engine import InpaintEngine

# Initialize FastAPI app
app = FastAPI(
    title="RePaintAI Advanced API",
    description="AI-powered image inpainting with SAM, Gemini, and LaMa",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI models
print("🚀 Initializing AI models...")
sam_segmenter = SAMSegmenter(model_type="vit_b")
gemini_ai = GeminiMaskIntelligence()
lama_inpainter = LaMaInpainter()
fallback_engine = InpaintEngine()  # OpenCV fallback
print("✓ Models initialized")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "RePaintAI Advanced",
        "status": "running",
        "version": "2.0.0",
        "features": {
            "sam_segmentation": sam_segmenter.predictor is not None,
            "gemini_ai": gemini_ai.model is not None,
            "lama_inpainting": lama_inpainter.session is not None,
            "opencv_fallback": True
        }
    }

@app.post("/inpaint/advanced")
async def inpaint_advanced(
    image: UploadFile = File(...),
    mask: Optional[UploadFile] = File(None),
    click_points: Optional[str] = Form(None),
    text_prompt: Optional[str] = Form(None),
    use_lama: bool = Form(True),
    use_poisson: bool = Form(True),
    expand_pixels: int = Form(10)
):
    """
    Advanced inpainting with AI-powered mask generation
    
    Pipeline:
    1. User provides: image + (click points OR text prompt OR manual mask)
    2. If click points: Use SAM to segment object
    3. If text prompt: Use Gemini to understand and create mask
    4. Combine and refine masks
    5. Inpaint with LaMa (or OpenCV fallback)
    6. Apply Poisson blending for seamless results
    
    Args:
        image: Input image
        mask: Optional manual mask
        click_points: JSON array of click coordinates [[x1,y1], [x2,y2], ...]
        text_prompt: Text description of what to remove
        use_lama: Use LaMa model (fallback to OpenCV if unavailable)
        use_poisson: Apply Poisson blending
        expand_pixels: Pixels to expand mask
    """
    try:
        start_time = time.time()
        
        # Read image
        image_bytes = await image.read()
        img_array = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Initialize final mask
        final_mask = None
        mask_source = "none"
        
        # STEP A: Process click points with SAM
        if click_points:
            try:
                points = json.loads(click_points)
                if points and len(points) > 0:
                    sam_mask = sam_segmenter.segment_from_points(img, points)
                    final_mask = sam_mask
                    mask_source = "sam_clicks"
                    print(f"✓ SAM mask from {len(points)} points")
            except Exception as e:
                print(f"SAM segmentation failed: {e}")
        
        # STEP B: Process text prompt with Gemini
        if text_prompt and text_prompt.strip():
            try:
                # Get Gemini instructions
                instructions = gemini_ai.get_mask_instructions(img, text_prompt)
                
                # Create mask from instructions
                gemini_mask = create_mask_from_instructions(img, instructions)
                
                # Combine with SAM mask if exists
                if final_mask is not None:
                    final_mask = combine_masks([final_mask, gemini_mask], operation="union")
                    mask_source = "sam_gemini_combined"
                else:
                    final_mask = gemini_mask
                    mask_source = "gemini_text"
                
                print(f"✓ Gemini mask: {instructions.get('target', 'unknown')}")
                
            except Exception as e:
                print(f"Gemini processing failed: {e}")
        
        # STEP C: Use manual mask if provided and no AI mask
        if final_mask is None and mask:
            mask_bytes = await mask.read()
            mask_array = np.frombuffer(mask_bytes, np.uint8)
            manual_mask = cv2.imdecode(mask_array, cv2.IMREAD_GRAYSCALE)
            
            if manual_mask is not None:
                # Resize if needed
                if manual_mask.shape[:2] != img.shape[:2]:
                    manual_mask = cv2.resize(
                        manual_mask,
                        (img.shape[1], img.shape[0]),
                        interpolation=cv2.INTER_NEAREST
                    )
                final_mask = manual_mask
                mask_source = "manual"
                print("✓ Using manual mask")
        
        # Validate mask
        if final_mask is None:
            raise HTTPException(
                status_code=400,
                detail="No mask provided. Use click_points, text_prompt, or upload a mask."
            )
        
        # STEP C (continued): Expand mask if requested
        if expand_pixels > 0:
            final_mask = expand_mask(final_mask, expand_pixels)
            print(f"✓ Expanded mask by {expand_pixels}px")
        
        # STEP D: Perform inpainting
        if use_lama and lama_inpainter.session is not None:
            # Use LaMa for high-quality inpainting
            result = lama_inpainter.inpaint(img, final_mask, use_poisson=use_poisson)
            inpaint_method = "lama"
            print("✓ LaMa inpainting complete")
        else:
            # Fallback to OpenCV
            result = fallback_engine.inpaint_telea(img, final_mask, radius=7)
            inpaint_method = "opencv_telea"
            
            # STEP E: Apply Poisson blending for fallback
            if use_poisson:
                result = poisson_blend(img, result, final_mask)
            
            print("✓ OpenCV inpainting complete")
        
        # Optional enhancement
        result = enhance_result(result, final_mask)
        
        # Encode result
        success, buffer = cv2.imencode('.png', result)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to encode result")
        
        processing_time = time.time() - start_time
        
        # Return with metadata
        return StreamingResponse(
            io.BytesIO(buffer.tobytes()),
            media_type="image/png",
            headers={
                "X-Processing-Time": str(processing_time),
                "X-Mask-Source": mask_source,
                "X-Inpaint-Method": inpaint_method,
                "X-Poisson-Blend": str(use_poisson)
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.post("/analyze-image")
async def analyze_image(image: UploadFile = File(...)):
    """
    Analyze image with Gemini AI
    
    Returns image description and suggestions
    """
    try:
        # Read image
        image_bytes = await image.read()
        img_array = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image")
        
        # Analyze with Gemini
        description = gemini_ai.analyze_image(img)
        
        return {
            "description": description,
            "size": {"width": img.shape[1], "height": img.shape[0]},
            "channels": img.shape[2] if len(img.shape) > 2 else 1
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/segment-object")
async def segment_object(
    image: UploadFile = File(...),
    points: str = Form(...)
):
    """
    Segment object using SAM from click points
    
    Returns binary mask as image
    """
    try:
        # Read image
        image_bytes = await image.read()
        img_array = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image")
        
        # Parse points
        point_list = json.loads(points)
        
        # Segment with SAM
        mask = sam_segmenter.segment_from_points(img, point_list)
        
        # Encode mask
        success, buffer = cv2.imencode('.png', mask)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to encode mask")
        
        return StreamingResponse(
            io.BytesIO(buffer.tobytes()),
            media_type="image/png"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/models/status")
async def models_status():
    """Get status of all AI models"""
    return {
        "sam": {
            "available": sam_segmenter.predictor is not None,
            "model_type": sam_segmenter.model_type if sam_segmenter.predictor else None
        },
        "gemini": {
            "available": gemini_ai.model is not None,
            "model": "gemini-1.5-flash" if gemini_ai.model else None
        },
        "lama": {
            "available": lama_inpainter.session is not None,
            "input_size": lama_inpainter.input_size if lama_inpainter.session else None
        },
        "opencv_fallback": {
            "available": True,
            "algorithms": ["telea", "navier-stokes"]
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
