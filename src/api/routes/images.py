"""
Image Generation API Routes
Provides endpoints for accessing generated images
"""

from fastapi import APIRouter, HTTPException
from fastapi import Depends # Added for authentication
from fastapi.responses import FileResponse
from pathlib import Path
from typing import List
import os
import logging # Added for logging

# Assuming you have a security module for JWT and role-based access
# from src.security.auth import get_current_user, has_role
# from src.security.roles import UserRole # Assuming you have a UserRole enum

logger = logging.getLogger(__name__) # Initialize logger

router = APIRouter()

# Image directory
# Use an environment variable for explicit configuration, fall back to a sensible default
_configured_image_dir = os.getenv("GENERATED_IMAGES_PATH")
if _configured_image_dir:
    IMAGE_DIR = Path(_configured_image_dir).resolve()
    logger.info(f"Using configured IMAGE_DIR from env: {IMAGE_DIR}")
else:
    # Default fallback: project root / generated_images
    IMAGE_DIR = Path.cwd() / "generated_images"
    logger.warning(f"GENERATED_IMAGES_PATH not set, using default: {IMAGE_DIR}")

# Ensure the directory exists
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
logger.info(f"Image directory set to: {IMAGE_DIR}")

@router.get("/images")
async def list_images():
    """List all generated images"""
    try:
        if not IMAGE_DIR.exists():
            return {"images": [], "count": 0}
        
        image_files = []
        for file_path in IMAGE_DIR.glob("*.png"):
            stat = file_path.stat()
            image_files.append({
                "filename": file_path.name,
                "path": str(file_path),
                "size": stat.st_size,
                "created": stat.st_ctime
            })
        
        # Sort by creation time (newest first)
        image_files.sort(key=lambda x: x["created"], reverse=True)
        
        return {
            "images": image_files,
            "count": len(image_files),
            "directory": str(IMAGE_DIR)
        }
    except Exception as e:
        logger.error(f"Failed to list images: {e}", exc_info=True) # Added audit logging
        raise HTTPException(status_code=500, detail=f"Error listing images: {str(e)}")

@router.get("/images/{filename}")
# Add authentication dependency here if needed, e.g., depends=Depends(get_current_user)
async def get_image(filename: str): # , current_user: dict = Depends(get_current_user)
    """Get a specific image file"""
    try:
        image_path = IMAGE_DIR / filename
        
        if not image_path.exists():
            raise HTTPException(status_code=404, detail=f"Image '{filename}' not found")
        
        # Security: Prevent path traversal
        if not image_path.is_relative_to(IMAGE_DIR):
            raise HTTPException(status_code=400, detail="Invalid image path provided")
        
        # Determine media type dynamically
        media_type = "application/octet-stream" # Default fallback
        if image_path.suffix.lower() == ".png":
            media_type = "image/png"
        elif image_path.suffix.lower() in [".jpg", ".jpeg"]:
            media_type = "image/jpeg"
        # Add more types as needed
        
        return FileResponse(
            path=image_path,
            media_type=media_type, # Dynamic media type
            filename=filename
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to serve image '{filename}': {e}", exc_info=True) # Added audit logging
        raise HTTPException(status_code=500, detail=f"Error serving image: {str(e)}")

@router.delete("/images/{filename}")
# Add authentication and authorization dependency here, e.g., depends=Depends(has_role([UserRole.ADMIN, UserRole.DEVELOPER]))
async def delete_image(filename: str): # , current_user: dict = Depends(has_role([UserRole.ADMIN, UserRole.DEVELOPER]))
    """Delete a specific image"""
    try:
        image_path = IMAGE_DIR / filename
        
        if not image_path.exists():
            raise HTTPException(status_code=404, detail=f"Image '{filename}' not found")
        
        # Security: Prevent path traversal
        if not image_path.is_relative_to(IMAGE_DIR):
            raise HTTPException(status_code=400, detail="Invalid image path provided")
        
        os.remove(image_path)
        
        return {"message": f"Image {filename} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete image '{filename}': {e}", exc_info=True) # Added audit logging
        raise HTTPException(status_code=500, detail=f"Error deleting image: {str(e)}")
