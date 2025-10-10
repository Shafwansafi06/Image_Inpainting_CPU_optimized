"""
CPU-optimized inpainting engine with multiple algorithms
Supports OpenCV Telea, Navier-Stokes, and optional ONNX models
"""
import cv2
import numpy as np
from typing import Optional, Tuple
import os

class InpaintEngine:
    """Main inpainting engine with multiple algorithm support"""
    
    ALGORITHM_TELEA = "telea"
    ALGORITHM_NS = "navier-stokes"
    ALGORITHM_ONNX = "onnx"
    
    def __init__(self, onnx_model_path: Optional[str] = None):
        self.onnx_model = None
        if onnx_model_path and os.path.exists(onnx_model_path):
            try:
                import onnxruntime as ort
                self.onnx_model = ort.InferenceSession(
                    onnx_model_path, 
                    providers=['CPUExecutionProvider']
                )
                print(f"✓ ONNX model loaded: {onnx_model_path}")
            except Exception as e:
                print(f"✗ Failed to load ONNX model: {e}")
    
    def preprocess_mask(self, mask: np.ndarray) -> np.ndarray:
        """Ensure mask is binary uint8 (0 or 255)"""
        if len(mask.shape) == 3:
            mask = cv2.cvtColor(mask, cv2.COLOR_BGR2GRAY)
        
        if mask.dtype != np.uint8:
            mask = mask.astype(np.uint8)
        
        # Threshold to ensure binary
        _, mask_bin = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
        return mask_bin
    
    def inpaint_telea(
        self, 
        image: np.ndarray, 
        mask: np.ndarray, 
        radius: int = 3
    ) -> np.ndarray:
        """
        Fast Telea algorithm - good for small to medium regions
        Best for: removing objects, scratches, watermarks
        """
        mask_bin = self.preprocess_mask(mask)
        result = cv2.inpaint(
            image, 
            mask_bin, 
            inpaintRadius=radius, 
            flags=cv2.INPAINT_TELEA
        )
        return result
    
    def inpaint_navier_stokes(
        self, 
        image: np.ndarray, 
        mask: np.ndarray, 
        radius: int = 3
    ) -> np.ndarray:
        """
        Navier-Stokes algorithm - better for texture preservation
        Best for: larger regions, textured backgrounds
        """
        mask_bin = self.preprocess_mask(mask)
        result = cv2.inpaint(
            image, 
            mask_bin, 
            inpaintRadius=radius, 
            flags=cv2.INPAINT_NS
        )
        return result
    
    def inpaint_onnx(
        self, 
        image: np.ndarray, 
        mask: np.ndarray
    ) -> np.ndarray:
        """
        ONNX-based inpainting (e.g., LaMa model)
        Best for: complex textures, large regions, photo-realistic results
        """
        if self.onnx_model is None:
            raise ValueError("ONNX model not loaded")
        
        # Preprocess for ONNX model (example for LaMa)
        # Adjust based on your specific model requirements
        h, w = image.shape[:2]
        img_normalized = image.astype(np.float32) / 255.0
        img_transposed = img_normalized.transpose(2, 0, 1)[None, ...]
        
        mask_normalized = (mask > 127).astype(np.float32)[None, None, ...]
        
        # Run inference
        input_name = self.onnx_model.get_inputs()[0].name
        outputs = self.onnx_model.run(None, {input_name: img_transposed})
        
        # Postprocess
        result = outputs[0][0].transpose(1, 2, 0)
        result = np.clip(result * 255.0, 0, 255).astype(np.uint8)
        
        return result
    
    def auto_enhance(self, image: np.ndarray) -> np.ndarray:
        """Apply subtle enhancement to improve visual quality"""
        # Convert to LAB color space for better color preservation
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel for contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_enhanced = clahe.apply(l)
        
        # Merge and convert back
        enhanced_lab = cv2.merge([l_enhanced, a, b])
        enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
        
        return enhanced
    
    def inpaint(
        self,
        image: np.ndarray,
        mask: np.ndarray,
        algorithm: str = ALGORITHM_TELEA,
        radius: int = 5,
        enhance: bool = True
    ) -> np.ndarray:
        """
        Main inpainting method with algorithm selection
        
        Args:
            image: Input image (BGR)
            mask: Binary mask (white = inpaint region)
            algorithm: Algorithm to use (telea, navier-stokes, onnx)
            radius: Inpainting radius (for OpenCV methods)
            enhance: Apply post-processing enhancement
        
        Returns:
            Inpainted image
        """
        if algorithm == self.ALGORITHM_TELEA:
            result = self.inpaint_telea(image, mask, radius)
        elif algorithm == self.ALGORITHM_NS:
            result = self.inpaint_navier_stokes(image, mask, radius)
        elif algorithm == self.ALGORITHM_ONNX:
            result = self.inpaint_onnx(image, mask)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")
        
        if enhance:
            result = self.auto_enhance(result)
        
        return result


def resize_for_performance(
    image: np.ndarray, 
    mask: np.ndarray, 
    max_dimension: int = 1024
) -> Tuple[np.ndarray, np.ndarray, Tuple[int, int]]:
    """
    Resize image and mask for faster processing
    Returns resized image, mask, and original size for upscaling
    """
    h, w = image.shape[:2]
    original_size = (w, h)
    
    if max(h, w) <= max_dimension:
        return image, mask, original_size
    
    # Calculate new dimensions
    if h > w:
        new_h = max_dimension
        new_w = int(w * (max_dimension / h))
    else:
        new_w = max_dimension
        new_h = int(h * (max_dimension / w))
    
    # Resize
    resized_image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    resized_mask = cv2.resize(mask, (new_w, new_h), interpolation=cv2.INTER_NEAREST)
    
    return resized_image, resized_mask, original_size


def upscale_result(
    result: np.ndarray, 
    original_size: Tuple[int, int]
) -> np.ndarray:
    """Upscale result back to original size"""
    return cv2.resize(result, original_size, interpolation=cv2.INTER_LANCZOS4)
