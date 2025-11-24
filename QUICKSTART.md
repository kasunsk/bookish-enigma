# Quick Start Guide

Get the Drawing Measurement Extractor up and running in 5 minutes!

## Step 1: Install System Dependencies

### Windows
1. **Poppler** (for PDF support):
   - Download from: https://github.com/oschwartz10612/poppler-windows/releases
   - Extract and add `bin` folder to your system PATH
   - Verify: Open PowerShell and run `pdftoppm -h` (should show help)

2. **Tesseract OCR** (optional - EasyOCR is recommended):
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Install and add to PATH

### macOS
```bash
brew install poppler tesseract
```

### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install poppler-utils tesseract-ocr
```

## Step 2: Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
python -m uvicorn app.main:app --reload
```

Backend should now be running at `http://localhost:8000`

**Note:** First time running will download EasyOCR models (~500MB) - this is normal!

## Step 3: Frontend Setup

Open a new terminal window:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend should now be running at `http://localhost:5173`

## Step 4: Test the Application

1. Open your browser and go to `http://localhost:5173`
2. Upload a test image (JPG/PNG) or PDF with visible dimensions
3. Wait for processing
4. View the extracted measurements!

## Troubleshooting

### "pdftoppm not found"
- Poppler is not installed or not in PATH
- Windows: Check PATH includes Poppler bin directory
- Restart terminal after adding to PATH

### "No OCR engine available"
- Install EasyOCR: `pip install easyocr`
- Or install Tesseract and ensure it's in PATH

### Backend won't start
- Check Python version: `python --version` (need 3.9+)
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Check port 8000 is not in use

### Frontend won't start
- Check Node.js version: `node --version` (need 16+)
- Delete `node_modules` and `package-lock.json`, then `npm install` again
- Check port 5173 is not in use

### CORS errors
- Ensure backend is running on port 8000
- Check browser console for specific error messages
- Verify CORS settings in `backend/app/main.py`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check API documentation at `http://localhost:8000/docs` (FastAPI auto-generated docs)
- Try uploading different types of drawings to test accuracy

Happy measuring! 📐

