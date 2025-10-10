"""
Simplified LaMa-style inpainting with OpenCV and advanced blending
This provides high-quality inpainting without requiring ONNX models
"""
import numpy as np
import cv2
from typing import Optional, Tuple

class SimpleLaMaInpainter:
    """High-quality inpainting using advanced OpenCV techniques"""
    
    def __init__(self):
        """Initialize the inpainter"""
        print("✓ Simple LaMa-style inpainter initialized (OpenCV-based)")
        self.available = True
    
    def inpaint(
        self,
        image: np.ndarray,
        mask: np.ndarray,
        use_poisson: bool = True
    ) -> np.ndarray:
        """
        Inpaint image using advanced OpenCV techniques
        
        Args:
            image: Input image (BGR, uint8)
            mask: Binary mask (0 or 255, uint8)
            use_poisson: Apply Poisson blending for seamless results
        
        Returns:
            Inpainted image (BGR, uint8)
        """
        try:
            # Ensure mask is binary
            _, mask_bin = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
            
            # Method 1: Telea algorithm (fast, good for small regions)
            result_telea = cv2.inpaint(image, mask_bin, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
            
            # Method 2: Navier-Stokes (better for textures)
            result_ns = cv2.inpaint(image, mask_bin, inpaintRadius=7, flags=cv2.INPAINT_NS)
            
            # Blend both results for best quality
            result = cv2.addWeighted(result_telea, 0.6, result_ns, 0.4, 0)
            
            # Apply Poisson blending for seamless integration
            if use_poisson:
                result = poisson_blend(image, result, mask_bin)
            
            # Enhance the result
            result = enhance_result(result, mask_bin)
            
            return result
            
        except Exception as e:
            print(f"Inpainting failed: {e}")
            # Fallback to simple Telea
            _, mask_bin = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
            return cv2.inpaint(image, mask_bin, inpaintRadius=7, flags=cv2.INPAINT_TELEA)


def poisson_blend(
    source: np.ndarray,
    target: np.ndarray,
    mask: np.ndarray,
    method: str = "normal"
) -> np.ndarray:
    """
    Poisson blending for seamless image integration
    
    Args:
        source: Original image (BGR)
        target: Inpainted image (BGR)
        mask: Binary mask (0 or 255)
        method: Blending method ('normal' or 'mixed')
    
    Returns:
        Blended image (BGR)
    """
    try:
        # Ensure mask is binary
        _, mask_bin = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
        
        # Find mask center
        moments = cv2.moments(mask_bin)
        if moments["m00"] == 0:
            return target
        
        cx = int(moments["m10"] / moments["m00"])
        cy = int(moments["m01"] / moments["m00"])
        center = (cx, cy)
        
        # Choose blending flag
        if method == "mixed":
            flags = cv2.MIXED_CLONE
        else:
            flags = cv2.NORMAL_CLONE
        
        # Perform Poisson blending
        result = cv2.seamlessClone(
            target, source, mask_bin, center, flags
        )
        
        return result
        
    except Exception as e:
        print(f"Poisson blending failed: {e}, using alpha blend")
        return alpha_blend(source, target, mask)


def alpha_blend(
    source: np.ndarray,
    target: np.ndarray,
    mask: np.ndarray,
    feather_size: int = 5
) -> np.ndarray:
    """
    Alpha blending with feathered edges
    
    Args:
        source: Original image
        target: Inpainted image
        mask: Binary mask
        feather_size: Size of feathering kernel
    
    Returns:
        Blended image
    """
    # Create feathered mask
    mask_float = mask.astype(np.float32) / 255.0
    
    # Apply Gaussian blur for feathering
    if feather_size > 0:
        mask_float = cv2.GaussianBlur(
            mask_float,
            (feather_size * 2 + 1, feather_size * 2 + 1),
            0
        )
    
    # Expand mask to 3 channels
    mask_3ch = np.stack([mask_float] * 3, axis=2)
    
    # Blend
    result = (target * mask_3ch + source * (1 - mask_3ch)).astype(np.uint8)
    
    return result


def enhance_result(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """
    Enhance inpainted region for better quality
    
    Args:
        image: Inpainted image
        mask: Inpainting mask
    
    Returns:
        Enhanced image
    """
    # Apply bilateral filter to inpainted region for smoothness
    enhanced = image.copy()
    
    # Find inpainted region
    _, mask_bin = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
    
    # Apply bilateral filter
    filtered = cv2.bilateralFilter(image, 9, 75, 75)
    
    # Blend filtered result only in masked region
    mask_3ch = np.stack([mask_bin] * 3, axis=2).astype(np.float32) / 255.0
    enhanced = (filtered * mask_3ch + image * (1 - mask_3ch)).astype(np.uint8)
    
    return enhanced


# Alias for compatibility
LaMaInpainter = SimpleLaMaInpainter
