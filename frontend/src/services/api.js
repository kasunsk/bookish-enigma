import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});

export const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/upload', formData);
  return response.data;
};

export const processDrawing = async (fileId) => {
  const response = await api.post('/process', null, {
    params: { file_id: fileId },
  });
  return response.data;
};

export const calculateMeasurements = async (fileId, referenceScale = null, referenceUnit = 'cm') => {
  const params = {
    file_id: fileId,
    reference_unit: referenceUnit,
  };
  
  if (referenceScale !== null && referenceScale !== undefined) {
    params.reference_scale = referenceScale;
  }
  
  const response = await api.post('/measure', null, {
    params: params,
  });
  return response.data;
};

export default api;

