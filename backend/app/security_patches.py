"""
Security patches and utilities for RePaintAI backend
Apply these patches to enhance security and reliability
"""
import os
import re
import gc
import logging
from typing import Optional, Tuple
from contextlib import contextmanager
from fastapi import UploadFile, HTTPException
from functools import wraps
import asyncio

logger = logging.getLogger(__name__)

# Configuration
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 50 * 1024 * 1024))  # 50MB
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}
MAX_IMAGE_DIMENSION = 8192  # Prevent extremely large images


class SecureAPIKeyHandler:
    """Secure API key management"""
    
    def __init__(self, api_key: Optional[str] = None, key_type: str = "gemini"):
        self.api_key = api_key or os.getenv(f"{key_type.upper()}_API_KEY")
        self._safe_key = None
        
        if self.api_key:
            if not self._validate_api_key(self.api_key, key_type):
                raise ValueError(f"Invalid {key_type} API key format")
            self._safe_key = self._mask_key(self.api_key)
            logger.info(f"{key_type} API key loaded: {self._safe_key}")
        else:
            logger.warning(f"{key_type} API key not found")
    
    def _validate_api_key(self, key: str, key_type: str) -> bool:
        """Validate API key format"""
        if key_type == "gemini":
            # Gemini keys typically start with AIza...
            return bool(re.match(r'^AIza[0-9A-Za-z_-]{35}$', key))
        return len(key) > 10  # Basic validation for other types
    
    def _mask_key(self, key: str) -> str:
        """Mask API key for logging"""
        if len(key) < 10:
            return "***"
        return f"{key[:4]}...{key[-4:]}"
    
    def get_key(self) -> Optional[str]:
        """Get the actual key (use sparingly)"""
        return self.api_key
    
    def get_safe_key(self) -> str:
        """Get masked key for logging"""
        return self._safe_key or "not-set"


async def validate_upload(
    file: UploadFile,
    max_size: int = MAX_FILE_SIZE,
    allowed_types: set = ALLOWED_IMAGE_TYPES
) -> bool:
    """
    Validate uploaded file for security
    
    Args:
        file: Uploaded file
        max_size: Maximum file size in bytes
        allowed_types: Set of allowed MIME types
    
    Returns:
        True if valid
    
    Raises:
        HTTPException: If validation fails
    """
    # Check content type
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{file.content_type}'. Allowed: {', '.join(allowed_types)}"
        )
    
    # Check file size by reading in chunks
    total_size = 0
    chunk_size = 1024 * 1024  # 1MB chunks
    
    await file.seek(0)
    while chunk := await file.read(chunk_size):
        total_size += len(chunk)
        if total_size > max_size:
            raise HTTPException(
                status_code=413,
                detail=f"File too large ({total_size / 1024 / 1024:.1f}MB). Maximum: {max_size / 1024 / 1024}MB"
            )
    
    await file.seek(0)  # Reset for actual processing
    logger.info(f"File validation passed: {file.filename} ({total_size / 1024:.1f}KB)")
    return True


def validate_image_dimensions(image_array, max_dimension: int = MAX_IMAGE_DIMENSION):
    """
    Validate image dimensions to prevent memory issues
    
    Args:
        image_array: NumPy array of image
        max_dimension: Maximum allowed dimension
    
    Raises:
        HTTPException: If dimensions too large
    """
    if image_array is None or image_array.size == 0:
        raise HTTPException(status_code=400, detail="Invalid or empty image")
    
    h, w = image_array.shape[:2]
    if h > max_dimension or w > max_dimension:
        raise HTTPException(
            status_code=400,
            detail=f"Image too large ({w}x{h}). Maximum dimension: {max_dimension}px"
        )
    
    # Check total pixels
    max_pixels = max_dimension * max_dimension
    if h * w > max_pixels:
        raise HTTPException(
            status_code=400,
            detail=f"Image has too many pixels ({h * w}). Maximum: {max_pixels}"
        )
    
    logger.debug(f"Image dimensions valid: {w}x{h}")


@contextmanager
def managed_image_processing():
    """
    Context manager for proper memory cleanup in image processing
    
    Usage:
        with managed_image_processing():
            img = process_image(...)
            # Processing happens here
        # Memory automatically cleaned up
    """
    try:
        yield
    finally:
        # Force garbage collection
        gc.collect()


def with_timeout(seconds: int = 30):
    """
    Decorator to add timeout to async functions
    
    Usage:
        @with_timeout(seconds=10)
        async def my_function():
            ...
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await asyncio.wait_for(
                    func(*args, **kwargs),
                    timeout=seconds
                )
            except asyncio.TimeoutError:
                logger.error(f"Function {func.__name__} timed out after {seconds}s")
                raise HTTPException(
                    status_code=504,
                    detail=f"Request timeout after {seconds}s"
                )
        return wrapper
    return decorator


def safe_error_response(error: Exception, include_details: bool = False) -> dict:
    """
    Create safe error response that doesn't leak sensitive info
    
    Args:
        error: The exception that occurred
        include_details: Whether to include detailed error info (dev mode only)
    
    Returns:
        Safe error dictionary
    """
    error_type = error.__class__.__name__
    
    # Map common errors to user-friendly messages
    error_messages = {
        "ValueError": "Invalid input provided",
        "MemoryError": "Image too large to process",
        "FileNotFoundError": "Required resource not found",
        "PermissionError": "Access denied",
        "TimeoutError": "Processing took too long",
    }
    
    safe_message = error_messages.get(error_type, "An error occurred during processing")
    
    response = {
        "error": error_type,
        "message": safe_message,
    }
    
    # Only include details in development
    if include_details and os.getenv("ENVIRONMENT", "production") == "development":
        response["details"] = str(error)
    
    return response


class RateLimitConfig:
    """Configuration for rate limiting"""
    
    # Requests per minute for different endpoints
    INPAINT_BASIC = int(os.getenv("RATE_LIMIT_INPAINT", "10"))  # 10/min
    INPAINT_ADVANCED = int(os.getenv("RATE_LIMIT_ADVANCED", "5"))  # 5/min
    ANALYZE_IMAGE = int(os.getenv("RATE_LIMIT_ANALYZE", "20"))  # 20/min
    SEGMENT_OBJECT = int(os.getenv("RATE_LIMIT_SEGMENT", "15"))  # 15/min


def get_secure_cors_config():
    """
    Get secure CORS configuration
    
    Returns:
        Dictionary with CORS settings
    """
    # Load allowed origins from environment
    allowed_origins = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:3000"
    ).split(",")
    
    return {
        "allow_origins": allowed_origins,
        "allow_credentials": True,
        "allow_methods": ["GET", "POST", "OPTIONS"],  # Only what's needed
        "allow_headers": [
            "Content-Type",
            "Accept",
            "Authorization",
            "X-Requested-With"
        ],
        "expose_headers": [
            "X-Processing-Time",
            "X-Algorithm",
            "X-Mask-Source",
            "X-Inpaint-Method"
        ],
        "max_age": 3600  # Cache preflight for 1 hour
    }


# Logging configuration helper
def setup_logging(log_level: str = None, log_file: str = None):
    """
    Configure application logging
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Path to log file (optional)
    """
    import sys
    from pathlib import Path
    
    log_level = log_level or os.getenv("LOG_LEVEL", "INFO")
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(simple_formatter)
    
    handlers = [console_handler]
    
    # File handler (optional)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel("DEBUG")
        file_handler.setFormatter(detailed_formatter)
        handlers.append(file_handler)
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        handlers=handlers,
        force=True  # Override existing config
    )
    
    # Set specific loggers
    logging.getLogger("uvicorn").setLevel("INFO")
    logging.getLogger("fastapi").setLevel("INFO")
    logging.getLogger("PIL").setLevel("WARNING")
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging configured: level={log_level}, file={log_file}")
    return logger


# Environment configuration helper
class Config:
    """Centralized configuration management"""
    
    # Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    MODELS_DIR = os.path.join(BASE_DIR, "models")
    
    # Model paths
    LAMA_MODEL_PATH = os.getenv("LAMA_MODEL_PATH", os.path.join(MODELS_DIR, "lama_fp32.onnx"))
    SAM_MODEL_PATH = os.getenv("SAM_MODEL_PATH", os.path.join(MODELS_DIR, "sam_vit_b.pth"))
    
    # File limits
    MAX_FILE_SIZE = MAX_FILE_SIZE
    MAX_IMAGE_DIMENSION = MAX_IMAGE_DIMENSION
    ALLOWED_IMAGE_TYPES = ALLOWED_IMAGE_TYPES
    
    # API configuration
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    
    # Rate limiting
    RATE_LIMITS = RateLimitConfig()
    
    # Environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", "production")
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    
    # Processing
    DEFAULT_MAX_DIMENSION = int(os.getenv("DEFAULT_MAX_DIMENSION", "1024"))
    
    @classmethod
    def is_development(cls) -> bool:
        """Check if running in development mode"""
        return cls.ENVIRONMENT == "development" or cls.DEBUG


if __name__ == "__main__":
    # Test security utilities
    print("Testing security patches...")
    
    # Test API key handler
    try:
        handler = SecureAPIKeyHandler(api_key="AIzaAbcdef1234567890123456789012345678", key_type="gemini")
        print(f"✓ API key handler works: {handler.get_safe_key()}")
    except ValueError as e:
        print(f"✗ API key validation failed: {e}")
    
    # Test config
    print(f"✓ Config loaded: {Config.MODELS_DIR}")
    print(f"✓ Max file size: {Config.MAX_FILE_SIZE / 1024 / 1024}MB")
    print(f"✓ Environment: {Config.ENVIRONMENT}")
    
    print("\nAll security utilities ready!")
