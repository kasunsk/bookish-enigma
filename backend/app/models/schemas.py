from pydantic import BaseModel
from typing import Dict, List, Optional, Any


class MeasurementResponse(BaseModel):
    status: str
    file_id: str
    shape_type: str
    scale: str
    measured: Dict[str, str]
    annotations: List[Dict[str, Any]] = []


class ProcessingStatus(BaseModel):
    status: str
    file_id: str
    message: str
    geometry: Optional[Dict[str, Any]] = None
    ocr_results: Optional[Dict[str, Any]] = None

