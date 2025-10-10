"""
SAM (Segment Anything Model) integration for click-based object segmentation
"""
import numpy as np
import cv2
from typing import List, Tuple, Optional
import os

try:
    from segment_anything import sam_model_registry, SamPredictor
    SAM_AVAILABLE = True
except ImportError:
    SAM_AVAILABLE = False
    print("⚠ SAM not available. Install with: pip install segment-anything")

class SAMSegmenter:
    """Segment Anything Model wrapper for object segmentation"""
    
    def __init__(self, model_type: str = "vit_b", checkpoint_path: Optional[str] = None):
        """
        Initialize SAM model
        
        Args:
            model_type: Model size (vit_b, vit_l, vit_h)
            checkpoint_path: Path to SAM checkpoint file
        """
        self.predictor = None
        self.model_type = model_type
        
        if not SAM_AVAILABLE:
            print("⚠ SAM not available")
            return
        
        # Default checkpoint paths
        if checkpoint_path is None:
            checkpoint_path = f"app/models/sam_{model_type}.pth"
        
        if not os.path.exists(checkpoint_path):
            print(f"⚠ SAM checkpoint not found at {checkpoint_path}")
            print("Download from: https://github.com/facebookresearch/segment-anything#model-checkpoints")
            return
        
        try:
            sam = sam_model_registry[model_type](checkpoint=checkpoint_path)
            # Use CPU for compatibility
            sam.to(device="cpu")
            self.predictor = SamPredictor(sam)
            print(f"✓ SAM model loaded: {model_type}")
        except Exception as e:
            print(f"✗ Failed to load SAM: {e}")
    
    def segment_from_points(
        self,
        image: np.ndarray,
        points: List[Tuple[int, int]],
        labels: Optional[List[int]] = None
    ) -> np.ndarray:
        """
        Segment object from click points
        
        Args:
            image: Input image (RGB)
            points: List of (x, y) coordinates
            labels: List of labels (1=foreground, 0=background)
        
        Returns:
            Binary mask (0 or 255)
        """
        if self.predictor is None:
            # Fallback: create circular mask around points
            return self._fallback_point_mask(image, points)
        
        try:
            # Convert BGR to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image
            
            # Set image
            self.predictor.set_image(image_rgb)
            
            # Prepare points and labels
            point_coords = np.array(points)
            if labels is None:
                labels = [1] * len(points)  # All foreground
            point_labels = np.array(labels)
            
            # Predict mask
            masks, scores, logits = self.predictor.predict(
                point_coords=point_coords,
                point_labels=point_labels,
                multimask_output=True
            )
            
            # Select best mask
            best_mask_idx = np.argmax(scores)
            mask = masks[best_mask_idx]
            
            # Convert to uint8
            mask_uint8 = (mask * 255).astype(np.uint8)
            
            return mask_uint8
            
        except Exception as e:
            print(f"SAM prediction failed: {e}")
            return self._fallback_point_mask(image, points)
    
    def segment_from_box(
        self,
        image: np.ndarray,
        box: Tuple[int, int, int, int]
    ) -> np.ndarray:
        """
        Segment object from bounding box
        
        Args:
            image: Input image (RGB)
            box: Bounding box (x1, y1, x2, y2)
        
        Returns:
            Binary mask (0 or 255)
        """
        if self.predictor is None:
            return self._fallback_box_mask(image, box)
        
        try:
            # Convert BGR to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image
            
            # Set image
            self.predictor.set_image(image_rgb)
            
            # Predict mask
            box_array = np.array(box)
            masks, scores, logits = self.predictor.predict(
                box=box_array,
                multimask_output=True
            )
            
            # Select best mask
            best_mask_idx = np.argmax(scores)
            mask = masks[best_mask_idx]
            
            # Convert to uint8
            mask_uint8 = (mask * 255).astype(np.uint8)
            
            return mask_uint8
            
        except Exception as e:
            print(f"SAM box prediction failed: {e}")
            return self._fallback_box_mask(image, box)
    
    def _fallback_point_mask(
        self,
        image: np.ndarray,
        points: List[Tuple[int, int]],
        radius: int = 50
    ) -> np.ndarray:
        """Fallback: create circular mask around points"""
        h, w = image.shape[:2]
        mask = np.zeros((h, w), dtype=np.uint8)
        
        for x, y in points:
            cv2.circle(mask, (x, y), radius, 255, -1)
        
        return mask
    
    def _fallback_box_mask(
        self,
        image: np.ndarray,
        box: Tuple[int, int, int, int]
    ) -> np.ndarray:
        """Fallback: create rectangular mask from box"""
        h, w = image.shape[:2]
        mask = np.zeros((h, w), dtype=np.uint8)
        
        x1, y1, x2, y2 = box
        cv2.rectangle(mask, (x1, y1), (x2, y2), 255, -1)
        
        return mask


def expand_mask(mask: np.ndarray, pixels: int) -> np.ndarray:
    """
    Expand mask by specified pixels
    
    Args:
        mask: Binary mask
        pixels: Number of pixels to expand
    
    Returns:
        Expanded mask
    """
    kernel = np.ones((pixels * 2 + 1, pixels * 2 + 1), np.uint8)
    expanded = cv2.dilate(mask, kernel, iterations=1)
    return expanded


def shrink_mask(mask: np.ndarray, pixels: int) -> np.ndarray:
    """
    Shrink mask by specified pixels
    
    Args:
        mask: Binary mask
        pixels: Number of pixels to shrink
    
    Returns:
        Shrunk mask
    """
    kernel = np.ones((pixels * 2 + 1, pixels * 2 + 1), np.uint8)
    shrunk = cv2.erode(mask, kernel, iterations=1)
    return shrunk


def smooth_mask(mask: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """
    Smooth mask edges
    
    Args:
        mask: Binary mask
        kernel_size: Gaussian kernel size
    
    Returns:
        Smoothed mask
    """
    smoothed = cv2.GaussianBlur(mask, (kernel_size, kernel_size), 0)
    _, smoothed = cv2.threshold(smoothed, 127, 255, cv2.THRESH_BINARY)
    return smoothed


def combine_masks(masks: List[np.ndarray], operation: str = "union") -> np.ndarray:
    """
    Combine multiple masks
    
    Args:
        masks: List of binary masks
        operation: 'union' or 'intersection'
    
    Returns:
        Combined mask
    """
    if not masks:
        return np.zeros((100, 100), dtype=np.uint8)
    
    result = masks[0].copy()
    
    for mask in masks[1:]:
        if operation == "union":
            result = cv2.bitwise_or(result, mask)
        elif operation == "intersection":
            result = cv2.bitwise_and(result, mask)
    
    return result
