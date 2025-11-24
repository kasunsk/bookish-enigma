import cv2
import numpy as np
from typing import Dict, List, Any
# Note: scikit-image removed from imports as it's not actually used
# from skimage import measure
# from scipy.spatial.distance import euclidean


class ImageProcessor:
    """Process images to detect geometry (lines, shapes, angles)"""
    
    def detect_geometry(self, image: np.ndarray) -> Dict[str, Any]:
        """Detect lines, shapes, and geometric features"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Detect lines using HoughLinesP
        lines = cv2.HoughLinesP(
            edges, 
            rho=1, 
            theta=np.pi/180, 
            threshold=100,
            minLineLength=50,
            maxLineGap=10
        )
        
        line_segments = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                length = np.sqrt((x2-x1)**2 + (y2-y1)**2)
                angle = np.degrees(np.arctan2(y2-y1, x2-x1))
                line_segments.append({
                    "start": [int(x1), int(y1)],
                    "end": [int(x2), int(y2)],
                    "length_pixels": float(length),
                    "angle": float(angle)
                })
        
        # Detect contours (shapes)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        shapes = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # Filter small noise
                perimeter = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
                
                shape_type = self._classify_shape(len(approx))
                shapes.append({
                    "type": shape_type,
                    "vertices": approx.tolist(),
                    "area_pixels": float(area),
                    "perimeter_pixels": float(perimeter)
                })
        
        return {
            "lines": line_segments,
            "shapes": shapes,
            "edges": edges.tolist() if edges.size < 10000 else []  # Limit size
        }
    
    def _classify_shape(self, vertex_count: int) -> str:
        """Classify shape based on vertex count"""
        if vertex_count == 3:
            return "triangle"
        elif vertex_count == 4:
            return "rectangle"
        elif vertex_count == 5:
            return "pentagon"
        elif vertex_count == 6:
            return "hexagon"
        elif vertex_count > 6:
            return "polygon"
        else:
            return "unknown"
    
    def calculate_line_lengths(self, lines: List[Dict]) -> List[float]:
        """Calculate lengths of detected lines"""
        return [line["length_pixels"] for line in lines]

