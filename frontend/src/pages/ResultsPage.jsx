import { useLocation, useNavigate } from 'react-router-dom';
import { useState } from 'react';
import ResultsTable from '../components/ResultsTable';
import AnnotatedPreview from '../components/AnnotatedPreview';
import { calculateMeasurements } from '../services/api';

const ResultsPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [measurements, setMeasurements] = useState(location.state?.measurements);
  const [editing, setEditing] = useState(false);
  const [referenceScale, setReferenceScale] = useState('');
  const [referenceUnit, setReferenceUnit] = useState('cm');
  const [recalculating, setRecalculating] = useState(false);

  const handleRecalculate = async () => {
    if (!location.state?.fileId) return;

    setRecalculating(true);
    try {
      const scale = referenceScale ? parseFloat(referenceScale) : null;
      const result = await calculateMeasurements(
        location.state.fileId,
        scale,
        referenceUnit
      );
      setMeasurements(result);
      setEditing(false);
    } catch (error) {
      console.error('Recalculation failed:', error);
      alert('Failed to recalculate. Please try again.');
    } finally {
      setRecalculating(false);
    }
  };

  const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
  const imageUrl = location.state?.fileId
    ? `${API_BASE_URL}/uploads/${location.state.fileId}`
    : null;

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4">
      <div className="max-w-6xl mx-auto">
        <div className="mb-6 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Measurement Results</h1>
            {location.state?.filename && (
              <p className="text-gray-600 mt-1">File: {location.state.filename}</p>
            )}
          </div>
          <div className="space-x-3">
            <button
              onClick={() => navigate('/')}
              className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition"
            >
              Upload New
            </button>
            <button
              onClick={() => setEditing(!editing)}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
            >
              {editing ? 'Cancel' : 'Edit Scale'}
            </button>
          </div>
        </div>

        {editing && (
          <div className="mb-6 bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold mb-4">Manual Scale Override</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Reference Scale (pixels per unit)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={referenceScale}
                  onChange={(e) => setReferenceScale(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 22"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Leave empty to use detected scale
                </p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Unit
                </label>
                <select
                  value={referenceUnit}
                  onChange={(e) => setReferenceUnit(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                >
                  <option value="mm">mm</option>
                  <option value="cm">cm</option>
                  <option value="m">m</option>
                  <option value="in">in</option>
                  <option value="ft">ft</option>
                </select>
              </div>
              <div className="flex items-end">
                <button
                  onClick={handleRecalculate}
                  disabled={recalculating}
                  className="w-full px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {recalculating ? 'Recalculating...' : 'Recalculate'}
                </button>
              </div>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <ResultsTable
              measurements={measurements?.measured || {}}
              scale={measurements?.scale}
            />
          </div>
          <div>
            <AnnotatedPreview
              imageUrl={imageUrl}
              annotations={measurements?.annotations || []}
              measurements={measurements?.measured || {}}
            />
          </div>
        </div>

        {measurements?.shape_type && (
          <div className="mt-6 bg-white rounded-lg shadow-md p-4">
            <p className="text-sm text-gray-600">
              <span className="font-semibold">Detected Shape:</span> {measurements.shape_type}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default ResultsPage;

