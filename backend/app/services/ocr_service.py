import cv2
import numpy as np
import re
from typing import Dict, List, Any
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    import easyocr
    EASYOCR_AVAILABLE = True
    easyocr_reader = None  # Will be initialized on first use
except ImportError:
    EASYOCR_AVAILABLE = False
    easyocr_reader = None


class OCRService:
    """Extract text and measurements from images using OCR"""
    
    def __init__(self):
        self.measurement_pattern = re.compile(
            r'(\d+\.?\d*)\s*(mm|cm|m|in|ft|inch|feet|meter|metre|centimeter|millimeter)',
            re.IGNORECASE
        )
        self._easyocr_reader = None
    
    def _get_easyocr_reader(self):
        """Lazy initialization of EasyOCR reader"""
        global easyocr_reader
        if EASYOCR_AVAILABLE and easyocr_reader is None:
            try:
                import logging
                import sys
                import io
                import os
                logger = logging.getLogger(__name__)
                logger.info("Initializing EasyOCR reader (this may take a moment on first use)...")
                
                # Set environment to UTF-8 to avoid encoding issues on Windows
                if sys.platform == 'win32':
                    os.environ['PYTHONIOENCODING'] = 'utf-8'
                
                # Suppress EasyOCR progress output to avoid encoding issues
                old_stdout = sys.stdout
                old_stderr = sys.stderr
                sys.stdout = io.StringIO()
                sys.stderr = io.StringIO()
                try:
                    easyocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)
                    logger.info("EasyOCR reader initialized successfully")
                except UnicodeEncodeError:
                    # Retry with different encoding handling
                    logger.info("Retrying EasyOCR initialization with encoding fix...")
                    easyocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)
                    logger.info("EasyOCR reader initialized successfully")
                finally:
                    sys.stdout = old_stdout
                    sys.stderr = old_stderr
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Failed to initialize EasyOCR: {e}. Will continue without OCR.")
                easyocr_reader = None
        return easyocr_reader
    
    def extract_measurements(self, image: np.ndarray) -> Dict[str, Any]:
        """Extract measurements from image using OCR"""
        # Preprocess image for better OCR
        processed_image = self._preprocess_for_ocr(image)
        
        # Try EasyOCR first (more accurate), fallback to Tesseract
        text_results = []
        
        reader = self._get_easyocr_reader()
        if EASYOCR_AVAILABLE and reader:
            try:
                import logging
                logger = logging.getLogger(__name__)
                results = reader.readtext(processed_image)
                for detection in results:
                    text = detection[1]
                    confidence = detection[2]
                    bbox = detection[0]
                    text_results.append({
                        "text": text,
                        "confidence": float(confidence),
                        "bbox": bbox
                    })
                logger.info(f"EasyOCR extracted {len(text_results)} text detections")
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"EasyOCR error: {e}, trying Tesseract fallback")
                # Fallback to Tesseract only if available and working
                if TESSERACT_AVAILABLE:
                    try:
                        text = pytesseract.image_to_string(processed_image)
                        text_results.append({
                            "text": text,
                            "confidence": 0.8,
                            "bbox": None
                        })
                        logger.info("Tesseract fallback successful")
                    except Exception as tess_err:
                        logger.warning(f"Tesseract also failed: {tess_err}. Continuing without OCR.")
                        # Continue without OCR - don't fail
                else:
                    logger.warning("No OCR engine available. Continuing without OCR.")
        elif TESSERACT_AVAILABLE:
            try:
                # Use Tesseract
                text = pytesseract.image_to_string(processed_image)
                text_results.append({
                    "text": text,
                    "confidence": 0.8,
                    "bbox": None
                })
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Tesseract error: {e}. Continuing without OCR.")
                # Don't return error - just continue with empty results
                text_results = []
        else:
            import logging
            logger = logging.getLogger(__name__)
            logger.info("No OCR engine available. Processing will continue without text extraction.")
            text_results = []
        
        # Extract measurements from text
        measurements = []
        if text_results:
            all_text = " ".join([r["text"] for r in text_results])
            
            for match in self.measurement_pattern.finditer(all_text):
                value = float(match.group(1))
                unit = match.group(2).lower()
                # Normalize units
                unit = self._normalize_unit(unit)
                
                measurements.append({
                    "value": value,
                    "unit": unit,
                    "full_text": match.group(0)
                })
        else:
            all_text = ""
        
        return {
            "measurements": measurements,
            "raw_text": all_text,
            "detections": text_results
        }
    
    def _preprocess_for_ocr(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image to improve OCR accuracy"""
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        return denoised
    
    def _normalize_unit(self, unit: str) -> str:
        """Normalize unit strings to standard format"""
        unit_map = {
            'mm': 'mm', 'millimeter': 'mm', 'millimeters': 'mm',
            'cm': 'cm', 'centimeter': 'cm', 'centimeters': 'cm',
            'm': 'm', 'meter': 'm', 'metre': 'm', 'meters': 'm', 'metres': 'm',
            'in': 'in', 'inch': 'in', 'inches': 'in',
            'ft': 'ft', 'feet': 'ft', 'foot': 'ft'
        }
        return unit_map.get(unit.lower(), unit.lower())

