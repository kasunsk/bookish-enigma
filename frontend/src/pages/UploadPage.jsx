import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import UploadZone from '../components/UploadZone';
import { processDrawing, calculateMeasurements } from '../services/api';

const UploadPage = () => {
  const navigate = useNavigate();
  const [processing, setProcessing] = useState(false);

  const handleUploadSuccess = async (uploadResult) => {
    setProcessing(true);
    
    try {
      // Process the drawing
      await processDrawing(uploadResult.file_id);
      
      // Calculate measurements
      const measurements = await calculateMeasurements(uploadResult.file_id);
      
      // Navigate to results page with data
      navigate('/results', {
        state: {
          fileId: uploadResult.file_id,
          filename: uploadResult.filename,
          measurements: measurements,
        },
      });
    } catch (error) {
      console.error('Processing failed:', error);
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to process drawing. Please try again.';
      alert(`Error: ${errorMessage}`);
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Drawing Measurement Extractor
          </h1>
          <p className="text-lg text-gray-600">
            Upload a technical drawing to automatically extract measurements and dimensions
          </p>
        </div>

        <UploadZone onUploadSuccess={handleUploadSuccess} />

        {processing && (
          <div className="mt-8 text-center">
            <div className="inline-flex items-center space-x-2 text-blue-600">
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                  fill="none"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
              <span>Processing drawing...</span>
            </div>
          </div>
        )}

        <div className="mt-12 bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">How it works</h2>
          <ol className="list-decimal list-inside space-y-2 text-gray-600">
            <li>Upload your technical drawing (PDF, JPG, or PNG)</li>
            <li>Our system detects shapes, lines, and dimension labels</li>
            <li>If one dimension is labeled, it's used as a scale reference</li>
            <li>All other dimensions are calculated automatically</li>
            <li>View results in a table and annotated preview</li>
          </ol>
        </div>
      </div>
    </div>
  );
};

export default UploadPage;

