import os
import aiofiles
from PIL import Image
from pdf2image import convert_from_path
import numpy as np
import cv2
from typing import Union


class FileHandler:
    """Handle file uploads and conversions"""
    
    async def save_uploaded_file(self, file, upload_dir: str) -> str:
        """Save uploaded file to disk"""
        # Sanitize filename to prevent path traversal
        filename = os.path.basename(file.filename)
        # Add timestamp to prevent overwrites
        import time
        name, ext = os.path.splitext(filename)
        timestamp = int(time.time() * 1000)
        safe_filename = f"{name}_{timestamp}{ext}"
        file_path = os.path.join(upload_dir, safe_filename)
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        return file_path
    
    async def load_image(self, file_path: str) -> np.ndarray:
        """Load image from file path, converting PDF if necessary"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            try:
                # Convert PDF to image (first page)
                images = convert_from_path(file_path, first_page=1, last_page=1, dpi=200)
                if not images:
                    raise ValueError("Could not extract image from PDF - no pages found")
                # Convert PIL to numpy array
                img_array = np.array(images[0])
                # Convert RGB to BGR for OpenCV
                img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                return img_array
            except Exception as e:
                error_msg = str(e)
                if "poppler" in error_msg.lower() or "pdftoppm" in error_msg.lower():
                    raise ValueError(
                        "PDF processing requires Poppler. Please install Poppler and ensure it's in your PATH. "
                        "Windows: Download from https://github.com/oschwartz10612/poppler-windows/releases"
                    )
                raise ValueError(f"Could not extract image from PDF: {error_msg}")
        else:
            # Load image file
            try:
                # Verify cv2 has imread before using it
                if not hasattr(cv2, 'imread'):
                    raise AttributeError(
                        f"cv2 module does not have 'imread' attribute. "
                        f"cv2 module: {cv2}, cv2 file: {getattr(cv2, '__file__', 'unknown')}, "
                        f"cv2 version: {getattr(cv2, '__version__', 'unknown')}, "
                        f"cv2 dir: {[x for x in dir(cv2) if 'read' in x.lower()][:5]}"
                    )
                img = cv2.imread(file_path)
                if img is None:
                    raise ValueError(f"Could not load image from {file_path}. File may be corrupted or unsupported format.")
                return img
            except AttributeError as e:
                # Re-raise with more context
                raise AttributeError(f"OpenCV imread error: {str(e)}")

