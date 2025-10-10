"""
Gemini AI integration for intelligent mask generation and editing
"""
import google.generativeai as genai
import numpy as np
import cv2
import base64
import json
import re
from typing import Dict, List, Tuple, Optional
import os

class GeminiMaskIntelligence:
    """Use Gemini to understand images and generate intelligent mask instructions"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini API
        
        Args:
            api_key: Google AI API key (or set GEMINI_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = None
        
        if not self.api_key:
            print("⚠ Gemini API key not found. Set GEMINI_API_KEY environment variable")
            print("Get your key at: https://makersuite.google.com/app/apikey")
            return
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            print("✓ Gemini AI initialized")
        except Exception as e:
            print(f"✗ Failed to initialize Gemini: {e}")
    
    def analyze_image(self, image: np.ndarray) -> str:
        """
        Get image description from Gemini
        
        Args:
            image: Input image (BGR)
        
        Returns:
            Image description
        """
        if self.model is None:
            return "Image analysis unavailable (Gemini not configured)"
        
        try:
            # Convert to RGB and encode
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            _, buffer = cv2.imencode('.jpg', image_rgb)
            image_b64 = base64.b64encode(buffer).decode('utf-8')
            
            # Create prompt
            prompt = """Describe this image in detail. Focus on:
            1. Main objects and their locations
            2. Background elements
            3. Any text, watermarks, or overlays
            4. Notable features or defects
            
            Be specific about positions (left, right, center, top, bottom)."""
            
            # Generate response
            response = self.model.generate_content([
                prompt,
                {"mime_type": "image/jpeg", "data": image_b64}
            ])
            
            return response.text
            
        except Exception as e:
            print(f"Gemini analysis failed: {e}")
            return f"Analysis failed: {str(e)}"
    
    def get_mask_instructions(
        self,
        image: np.ndarray,
        text_prompt: str,
        image_description: Optional[str] = None
    ) -> Dict:
        """
        Get mask editing instructions from Gemini based on text prompt
        
        Args:
            image: Input image (BGR)
            text_prompt: User's text description of what to remove
            image_description: Optional pre-generated image description
        
        Returns:
            Dictionary with mask instructions:
            {
                "action": "remove",
                "target": "watermark",
                "location": {"type": "box", "coords": [x1, y1, x2, y2]},
                "expand_pixels": 12,
                "exclude_regions": [{"type": "box", "coords": [x1, y1, x2, y2]}],
                "confidence": 0.9
            }
        """
        if self.model is None:
            return self._fallback_instructions(text_prompt)
        
        try:
            # Get image description if not provided
            if image_description is None:
                image_description = self.analyze_image(image)
            
            h, w = image.shape[:2]
            
            # Create detailed prompt
            prompt = f"""Given this image (size: {w}x{h}):
{image_description}

User wants to: "{text_prompt}"

Provide mask instructions in JSON format:
{{
    "action": "remove",
    "target": "description of what to remove",
    "location": {{
        "type": "box",
        "coords": [x1, y1, x2, y2],
        "description": "where it is"
    }},
    "expand_pixels": 10,
    "exclude_regions": [],
    "confidence": 0.9,
    "reasoning": "why these coordinates"
}}

Rules:
- Coordinates must be within image bounds (0-{w}, 0-{h})
- expand_pixels: how much to expand mask beyond object (5-20 typical)
- exclude_regions: areas to NOT include in mask
- Be precise with coordinates based on description
- Return ONLY valid JSON, no other text"""
            
            # Generate response
            response = self.model.generate_content(prompt)
            
            # Parse JSON from response
            instructions = self._parse_json_response(response.text)
            
            # Validate and fix coordinates
            instructions = self._validate_instructions(instructions, w, h)
            
            return instructions
            
        except Exception as e:
            print(f"Gemini mask instructions failed: {e}")
            return self._fallback_instructions(text_prompt)
    
    def refine_mask_with_context(
        self,
        image: np.ndarray,
        initial_mask: np.ndarray,
        text_prompt: str
    ) -> np.ndarray:
        """
        Refine an existing mask using Gemini's understanding
        
        Args:
            image: Input image (BGR)
            initial_mask: Initial binary mask
            text_prompt: User's refinement request
        
        Returns:
            Refined mask
        """
        if self.model is None:
            return initial_mask
        
        try:
            # Get mask bounding box
            contours, _ = cv2.findContours(initial_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contours:
                return initial_mask
            
            x, y, w, h = cv2.boundingRect(contours[0])
            
            # Ask Gemini for refinement
            instructions = self.get_mask_instructions(image, text_prompt)
            
            # Apply refinement
            refined_mask = initial_mask.copy()
            
            if "expand_pixels" in instructions and instructions["expand_pixels"] > 0:
                from .sam_segmentation import expand_mask
                refined_mask = expand_mask(refined_mask, instructions["expand_pixels"])
            
            # Apply exclusions
            if "exclude_regions" in instructions:
                for region in instructions["exclude_regions"]:
                    if region["type"] == "box":
                        x1, y1, x2, y2 = region["coords"]
                        refined_mask[y1:y2, x1:x2] = 0
            
            return refined_mask
            
        except Exception as e:
            print(f"Mask refinement failed: {e}")
            return initial_mask
    
    def _parse_json_response(self, text: str) -> Dict:
        """Extract JSON from Gemini response"""
        # Try to find JSON in response
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        # Fallback
        return self._fallback_instructions("unknown")
    
    def _validate_instructions(self, instructions: Dict, width: int, height: int) -> Dict:
        """Validate and fix instruction coordinates"""
        if "location" in instructions and "coords" in instructions["location"]:
            coords = instructions["location"]["coords"]
            if len(coords) == 4:
                x1, y1, x2, y2 = coords
                # Clamp to image bounds
                x1 = max(0, min(x1, width))
                y1 = max(0, min(y1, height))
                x2 = max(0, min(x2, width))
                y2 = max(0, min(y2, height))
                instructions["location"]["coords"] = [x1, y1, x2, y2]
        
        return instructions
    
    def _fallback_instructions(self, text_prompt: str) -> Dict:
        """Fallback instructions when Gemini is unavailable"""
        return {
            "action": "remove",
            "target": text_prompt,
            "location": {
                "type": "manual",
                "description": "User must draw mask manually"
            },
            "expand_pixels": 10,
            "exclude_regions": [],
            "confidence": 0.0,
            "reasoning": "Gemini AI not available - using fallback"
        }


def create_mask_from_instructions(
    image: np.ndarray,
    instructions: Dict
) -> np.ndarray:
    """
    Create binary mask from Gemini instructions
    
    Args:
        image: Input image
        instructions: Gemini mask instructions
    
    Returns:
        Binary mask (0 or 255)
    """
    h, w = image.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    
    if "location" not in instructions:
        return mask
    
    location = instructions["location"]
    
    if location["type"] == "box" and "coords" in location:
        x1, y1, x2, y2 = location["coords"]
        cv2.rectangle(mask, (x1, y1), (x2, y2), 255, -1)
    
    elif location["type"] == "circle" and "coords" in location:
        x, y, r = location["coords"]
        cv2.circle(mask, (x, y), r, 255, -1)
    
    # Apply expansion
    if "expand_pixels" in instructions and instructions["expand_pixels"] > 0:
        from .sam_segmentation import expand_mask
        mask = expand_mask(mask, instructions["expand_pixels"])
    
    # Apply exclusions
    if "exclude_regions" in instructions:
        for region in instructions["exclude_regions"]:
            if region["type"] == "box" and "coords" in region:
                x1, y1, x2, y2 = region["coords"]
                mask[y1:y2, x1:x2] = 0
    
    return mask
