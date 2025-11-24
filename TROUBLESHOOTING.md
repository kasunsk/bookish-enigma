# Troubleshooting Guide

## Error: "Failed to process drawing"

### Common Causes and Solutions

#### 1. **PDF Processing Error (Most Common)**

**Error Message:** "PDF processing requires Poppler" or "Could not extract image from PDF"

**Solution:**
- **Windows:** Download Poppler from https://github.com/oschwartz10612/poppler-windows/releases
- Extract the zip file
- Add the `bin` folder to your system PATH
- Restart your terminal/IDE
- Verify: Run `pdftoppm -h` in command prompt (should show help)

**Alternative:** Try uploading as PNG or JPG instead of PDF

#### 2. **EasyOCR Initialization (First Time Only)**

**Error Message:** Timeout or "EasyOCR error"

**What's happening:**
- EasyOCR downloads model files (~500MB) on first use
- This can take 2-5 minutes depending on internet speed
- The download happens automatically

**Solution:**
- Wait for the first request to complete (check backend logs)
- Ensure you have internet connection
- If it fails, you can install Tesseract as alternative:
  ```bash
  # Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
  # Then add to PATH
  ```

#### 3. **Image Loading Error**

**Error Message:** "Could not load image" or "File may be corrupted"

**Solutions:**
- Ensure file is a valid PNG, JPG, or PDF
- Try opening the file in an image viewer to verify it's not corrupted
- For PDFs, ensure Poppler is installed (see #1)

#### 4. **No Measurements Found**

**Not an error, but no results:**
- Drawing may not have visible dimension labels
- Try uploading a drawing with clear text labels like "4 cm" or "10 mm"
- Ensure text is readable (not too small or blurry)

### How to Debug

1. **Check Backend Logs:**
   ```powershell
   cd backend
   .\view_logs.ps1 -Follow
   ```

2. **Check Browser Console:**
   - Press F12 in browser
   - Go to Console tab
   - Look for error messages

3. **Test Backend Directly:**
   - Open http://localhost:8000/docs
   - Try the `/upload` endpoint manually
   - Check the response

### Quick Test

Try uploading a simple PNG image with visible text/dimensions first to verify the system works, then try PDFs.

### Still Having Issues?

1. Check that backend is running: http://localhost:8000/health
2. Check that frontend is running: http://localhost:5173
3. View detailed logs: `cd backend; .\view_logs.ps1`
4. Restart both servers if needed

