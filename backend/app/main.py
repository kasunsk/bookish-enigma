from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from app.models.schemas import MeasurementResponse, ProcessingStatus
from app.services.image_processor import ImageProcessor
from app.services.ocr_service import OCRService
from app.services.measurement_calculator import MeasurementCalculator
from app.utils.file_handler import FileHandler
import os
import logging
from typing import Optional
from datetime import datetime

# Configure logging
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, f"backend_{datetime.now().strftime('%Y%m%d')}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()  # Also log to console
    ]
)

logger = logging.getLogger(__name__)

app = FastAPI(title="Drawing Measurement Extractor API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
file_handler = FileHandler()
image_processor = ImageProcessor()
ocr_service = OCRService()
measurement_calculator = MeasurementCalculator()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")
UPLOAD_DIR = os.path.abspath(UPLOAD_DIR)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Serve uploaded files statically
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a drawing file (PDF, JPG, PNG, JPEG)"""
    try:
        logger.info(f"Upload request received: {file.filename}")
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        # Validate file type
        allowed_extensions = {'.pdf', '.jpg', '.jpeg', '.png'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            logger.warning(f"Unsupported file type: {file_ext}")
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Ensure upload directory exists
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        
        # Save file
        file_path = await file_handler.save_uploaded_file(file, UPLOAD_DIR)
        logger.info(f"File saved successfully: {file_path}")
        
        return JSONResponse({
            "status": "success",
            "file_id": os.path.basename(file_path),
            "filename": file.filename,
            "message": "File uploaded successfully"
        })
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"Upload failed: {str(e)}\n{traceback.format_exc()}"
        logger.error(f"Upload error: {error_detail}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/process")
async def process_drawing(file_id: str):
    """Process uploaded drawing to detect geometry and extract measurements"""
    try:
        logger.info(f"Processing request received for file: {file_id}")
        file_path = os.path.join(UPLOAD_DIR, file_id)
        
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise HTTPException(status_code=404, detail="File not found")
        
        logger.info(f"Loading image from: {file_path}")
        # Convert PDF to image if needed
        image = await file_handler.load_image(file_path)
        logger.info(f"Image loaded successfully. Shape: {image.shape}")
        
        # Detect geometry (lines, shapes)
        logger.info("Detecting geometry...")
        geometry_data = image_processor.detect_geometry(image)
        logger.info(f"Geometry detected: {len(geometry_data.get('lines', []))} lines, {len(geometry_data.get('shapes', []))} shapes")
        
        # Extract text/measurements via OCR (optional - system works without it)
        logger.info("Extracting measurements via OCR...")
        try:
            ocr_results = ocr_service.extract_measurements(image)
            if ocr_results.get('error'):
                logger.warning(f"OCR warning: {ocr_results.get('error')}")
            logger.info(f"OCR completed. Found {len(ocr_results.get('measurements', []))} measurements")
        except Exception as e:
            logger.warning(f"OCR failed but continuing: {e}")
            ocr_results = {
                "measurements": [],
                "raw_text": "",
                "detections": []
            }
        
        return JSONResponse({
            "status": "success",
            "file_id": file_id,
            "geometry": geometry_data,
            "ocr_results": ocr_results,
            "message": "Drawing processed successfully"
        })
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"Processing failed: {str(e)}\n{traceback.format_exc()}"
        logger.error(f"Processing error: {error_detail}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@app.post("/measure")
async def calculate_measurements(
    file_id: str,
    reference_scale: Optional[float] = None,
    reference_unit: Optional[str] = "cm"
):
    """Calculate measurements from processed drawing"""
    try:
        logger.info(f"Measurement calculation request for file: {file_id}")
        file_path = os.path.join(UPLOAD_DIR, file_id)
        
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise HTTPException(status_code=404, detail="File not found")
        
        # Load and process image
        logger.info("Loading image for measurement calculation...")
        image = await file_handler.load_image(file_path)
        geometry_data = image_processor.detect_geometry(image)
        ocr_results = ocr_service.extract_measurements(image)
        
        # Calculate measurements
        logger.info("Calculating measurements...")
        measurements = measurement_calculator.calculate(
            image=image,
            geometry=geometry_data,
            ocr_data=ocr_results,
            reference_scale=reference_scale,
            reference_unit=reference_unit
        )
        logger.info(f"Measurements calculated: {len(measurements.get('dimensions', {}))} dimensions")
        
        return MeasurementResponse(
            status="success",
            file_id=file_id,
            shape_type=measurements.get("shape_type", "unknown"),
            scale=measurements.get("scale", ""),
            measured=measurements.get("dimensions", {}),
            annotations=measurements.get("annotations", [])
        )
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"Measurement calculation failed: {str(e)}\n{traceback.format_exc()}"
        logger.error(f"Measurement calculation error: {error_detail}")
        raise HTTPException(status_code=500, detail=f"Measurement calculation failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "drawing-measurement-extractor"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

