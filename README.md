# Drawing Measurement Extractor

A web application that automatically extracts measurements from technical drawings (PDF, JPG, PNG) using computer vision and OCR.

## Features

- Upload PDF, JPG, PNG, or JPEG drawings
- Automatic geometry detection (lines, shapes, angles)
- OCR-based dimension extraction
- Automatic scale calculation from labeled dimensions
- Real-time measurement calculation
- Annotated preview with overlaid dimensions
- Manual scale override capability

## Tech Stack

### Backend
- Python 3.9+
- FastAPI
- OpenCV (image processing)
- EasyOCR / Tesseract (OCR)
- NumPy, scikit-image (geometric calculations)

### Frontend
- React 18
- Vite
- Tailwind CSS
- Axios

## Setup Instructions

### Prerequisites

1. **Python 3.9+** installed
2. **Node.js 16+** and npm installed
3. **System dependencies** (for OCR and PDF processing):
   - **Tesseract OCR** (optional, if not using EasyOCR):
     - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
     - macOS: `brew install tesseract`
     - Linux: `sudo apt-get install tesseract-ocr`
   
   - **Poppler** (for PDF conversion):
     - Windows: Download from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases) and add to PATH
     - macOS: `brew install poppler`
     - Linux: `sudo apt-get install poppler-utils`

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

**Note:** EasyOCR will download model files on first use (~500MB). This is normal and only happens once.

4. Run the backend server:
```bash
python -m uvicorn app.main:app --reload
```

Backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. (Optional) Create `.env` file to configure API URL:
```env
VITE_API_URL=http://localhost:8000
```

4. Run development server:
```bash
npm run dev
```

Frontend will run on `http://localhost:5173`

## Usage

1. Open the web application in your browser (`http://localhost:5173`)
2. Upload a technical drawing (PDF, JPG, or PNG)
3. Wait for processing (geometry detection + OCR)
4. View extracted measurements in the results table
5. Optionally edit the scale reference and recalculate
6. View annotated preview with overlaid dimensions

## API Endpoints

- `POST /upload` - Upload a drawing file
  - Body: multipart/form-data with `file` field
  - Returns: file_id and filename

- `POST /process` - Process uploaded drawing
  - Query params: `file_id`
  - Returns: geometry and OCR results

- `POST /measure` - Calculate measurements
  - Query params: `file_id`, `reference_scale` (optional), `reference_unit` (optional, default: "cm")
  - Returns: calculated measurements with annotations

- `GET /health` - Health check endpoint

## Project Structure

```
drawing-measurement-extractor/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI application
│   │   ├── models/
│   │   │   └── schemas.py          # Pydantic models
│   │   ├── services/
│   │   │   ├── image_processor.py  # Geometry detection
│   │   │   ├── ocr_service.py      # OCR extraction
│   │   │   └── measurement_calculator.py  # Measurement calculations
│   │   └── utils/
│   │       └── file_handler.py     # File upload/conversion
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/             # React components
│   │   ├── pages/                  # Page components
│   │   ├── services/               # API service
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Production Deployment

### Backend

1. Use a production ASGI server:
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

2. Set up proper file storage (AWS S3, Azure Blob, etc.) - update `FileHandler` class
3. Configure CORS for your production domain
4. Set up environment variables for sensitive configuration
5. Use a reverse proxy (Nginx) for production

### Frontend

1. Build for production:
```bash
cd frontend
npm run build
```

2. Serve static files via Nginx or similar web server
3. Configure API URL for production backend in environment variables

### Docker Deployment

Backend includes a Dockerfile. To build and run:

```bash
cd backend
docker build -t drawing-extractor-backend .
docker run -p 8000:8000 drawing-extractor-backend
```

## Troubleshooting

### OCR Not Working
- Ensure Tesseract is installed and in PATH, or install EasyOCR: `pip install easyocr`
- EasyOCR will download models on first use (requires internet connection)

### PDF Conversion Fails
- Ensure Poppler is installed and `pdftoppm` is in PATH
- On Windows, add Poppler bin directory to system PATH

### Image Processing Errors
- Ensure OpenCV is properly installed: `pip install opencv-python`
- Check that uploaded images are valid formats

### CORS Errors
- Ensure backend CORS settings include your frontend URL
- Check that both servers are running

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

