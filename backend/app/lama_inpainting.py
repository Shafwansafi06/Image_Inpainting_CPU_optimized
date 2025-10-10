"""
LaMa (Large Mask Inpainting) ONNX implementation with Poisson blending
"""
import numpy as np
import cv2
import onnxruntime as ort
from typing import Optional, Tuple
import os

class LaMaInpainter:
    """LaMa model for high-quality inpainting"""
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize LaMa ONNX model
        
        Args:
            model_path: Path to LaMa ONNX model file
        """
        self.session = None
        self.input_size = 512  # LaMa default input size
        
        if model_path is None:
            model_path = "app/models/lama_fp32.onnx"
        
        if not os.path.exists(model_path):
            print(f"⚠ LaMa model not found at {model_path}")
            print("Download or convert LaMa to ONNX format")
            print("Guide: https://github.com/advimman/lama")
            return
        
        try:
            # Use CPU execution provider
            self.session = ort.InferenceSession(
                model_path,
                providers=['CPUExecutionProvider']
            )
            
            # Get input/output names
            self.input_name = self.session.get_inputs()[0].name
            self.output_name = self.session.get_outputs()[0].name
            
            print(f"✓ LaMa ONNX model loaded from {model_path}")
            
        except Exception as e:
            print(f"✗ Failed to load LaMa model: {e}")
    
    def inpaint(
        self,
        image: np.ndarray,
        mask: np.ndarray,
        use_poisson: bool = True
    ) -> np.ndarray:
        """
        Inpaint image using LaMa
        
        Args:
            image: Input image (BGR, uint8)
            mask: Binary mask (0 or 255, uint8)
            use_poisson: Apply Poisson blending for seamless results
        
        Returns:
            Inpainted image (BGR, uint8)
        """
        if self.session is None:
            print("⚠ LaMa not available, using OpenCV fallback")
            return self._opencv_fallback(image, mask)
        
        try:
            # Store original size
            orig_h, orig_w = image.shape[:2]
            
            # Preprocess
            image_input, mask_input, pad_info = self._preprocess(image, mask)
            
            # Run inference
            outputs = self.session.run(
                [self.output_name],
                {self.input_name: image_input}
            )
            
            # Postprocess
            result = self._postprocess(outputs[0], orig_h, orig_w, pad_info)
            
            # Apply Poisson blending for seamless integration
            if use_poisson:
                result = poisson_blend(image, result, mask)
            
            return result
            
        except Exception as e:
            print(f"LaMa inpainting failed: {e}")
            return self._opencv_fallback(image, mask)
    
    def _preprocess(
        self,
        image: np.ndarray,
        mask: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, dict]:
        """
        Preprocess image and mask for LaMa
        
        Returns:
            Preprocessed image, mask, and padding info
        """
        h, w = image.shape[:2]
        
        # Calculate padding to make divisible by 8
        pad_h = (8 - h % 8) % 8
        pad_w = (8 - w % 8) % 8
        
        # Pad image
        image_padded = cv2.copyMakeBorder(
            image, 0, pad_h, 0, pad_w,
            cv2.BORDER_REFLECT
        )
        
        # Pad mask
        mask_padded = cv2.copyMakeBorder(
            mask, 0, pad_h, 0, pad_w,
            cv2.BORDER_CONSTANT, value=0
        )
        
        # Convert to RGB and normalize
        image_rgb = cv2.cvtColor(image_padded, cv2.COLOR_BGR2RGB)
        image_norm = image_rgb.astype(np.float32) / 255.0
        
        # Normalize mask
        mask_norm = (mask_padded > 127).astype(np.float32)
        
        # Create input tensor: [1, 4, H, W] (image + mask)
        image_tensor = image_norm.transpose(2, 0, 1)[None, ...]  # [1, 3, H, W]
        mask_tensor = mask_norm[None, None, ...]  # [1, 1, H, W]
        
        # Concatenate
        input_tensor = np.concatenate([image_tensor, mask_tensor], axis=1)
        
        pad_info = {"pad_h": pad_h, "pad_w": pad_w}
        
        return input_tensor.astype(np.float32), mask_tensor, pad_info
    
    def _postprocess(
        self,
        output: np.ndarray,
        orig_h: int,
        orig_w: int,
        pad_info: dict
    ) -> np.ndarray:
        """
        Postprocess LaMa output
        
        Args:
            output: Model output [1, 3, H, W]
            orig_h: Original height
            orig_w: Original width
            pad_info: Padding information
        
        Returns:
            Final image (BGR, uint8)
        """
        # Remove batch dimension and transpose
        output = output[0].transpose(1, 2, 0)  # [H, W, 3]
        
        # Denormalize
        output = np.clip(output * 255.0, 0, 255).astype(np.uint8)
        
        # Remove padding
        if pad_info["pad_h"] > 0:
            output = output[:-pad_info["pad_h"], :]
        if pad_info["pad_w"] > 0:
            output = output[:, :-pad_info["pad_w"]]
        
        # Resize to original size if needed
        if output.shape[:2] != (orig_h, orig_w):
            output = cv2.resize(output, (orig_w, orig_h), interpolation=cv2.INTER_LANCZOS4)
        
        # Convert RGB to BGR
        output_bgr = cv2.cvtColor(output, cv2.COLOR_RGB2BGR)
        
        return output_bgr
    
    def _opencv_fallback(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Fallback to OpenCV Telea when LaMa unavailable"""
        _, mask_bin = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
        result = cv2.inpaint(image, mask_bin, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
        return result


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
        print(f"Poisson blending failed: {e}, using direct blend")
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
