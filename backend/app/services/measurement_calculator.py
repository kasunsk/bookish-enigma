import cv2
import numpy as np
from typing import Dict, List, Any, Optional
from app.services.image_processor import ImageProcessor


class MeasurementCalculator:
    """Calculate real-world measurements from detected geometry and OCR data"""
    
    def __init__(self):
        self.image_processor = ImageProcessor()
    
    def calculate(
        self,
        image: np.ndarray,
        geometry: Dict[str, Any],
        ocr_data: Dict[str, Any],
        reference_scale: Optional[float] = None,
        reference_unit: str = "cm"
    ) -> Dict[str, Any]:
        """Calculate measurements using detected geometry and OCR"""
        
        measurements = ocr_data.get("measurements", [])
        lines = geometry.get("lines", [])
        shapes = geometry.get("shapes", [])
        
        # Determine scale from OCR measurements
        scale_info = self._determine_scale(measurements, lines, reference_scale, reference_unit)
        
        # Calculate dimensions for detected lines
        calculated_dimensions = {}
        annotations = []
        
        if scale_info["scale_factor"]:
            # Calculate measurements for each line
            for i, line in enumerate(lines[:10]):  # Limit to first 10 lines
                pixel_length = line["length_pixels"]
                real_length = pixel_length * scale_info["scale_factor"]
                
                dimension_name = f"line_{i+1}"
                calculated_dimensions[dimension_name] = f"{real_length:.2f} {scale_info['unit']}"
                
                annotations.append({
                    "type": "line",
                    "start": line["start"],
                    "end": line["end"],
                    "label": f"{real_length:.2f} {scale_info['unit']}"
                })
            
            # Calculate measurements for shapes
            for i, shape in enumerate(shapes[:5]):  # Limit to first 5 shapes
                if shape["type"] == "triangle":
                    # Calculate triangle sides
                    vertices = np.array(shape["vertices"]).reshape(-1, 2)
                    if len(vertices) == 3:
                        sides = self._calculate_triangle_sides(vertices)
                        for j, side_length in enumerate(sides):
                            real_length = side_length * scale_info["scale_factor"]
                            side_name = f"{shape['type']}_{i+1}_side_{chr(65+j)}"
                            calculated_dimensions[side_name] = f"{real_length:.2f} {scale_info['unit']}"
                
                elif shape["type"] == "rectangle":
                    vertices = np.array(shape["vertices"]).reshape(-1, 2)
                    if len(vertices) == 4:
                        width, height = self._calculate_rectangle_dimensions(vertices)
                        calculated_dimensions[f"{shape['type']}_{i+1}_width"] = f"{width * scale_info['scale_factor']:.2f} {scale_info['unit']}"
                        calculated_dimensions[f"{shape['type']}_{i+1}_height"] = f"{height * scale_info['scale_factor']:.2f} {scale_info['unit']}"
        
        # Determine shape type
        shape_type = "unknown"
        if shapes:
            shape_type = shapes[0]["type"]
        elif len(lines) >= 3:
            shape_type = "polygon"
        
        return {
            "shape_type": shape_type,
            "scale": scale_info["scale_description"],
            "dimensions": calculated_dimensions,
            "annotations": annotations,
            "scale_factor": scale_info["scale_factor"]
        }
    
    def _determine_scale(
        self,
        measurements: List[Dict],
        lines: List[Dict],
        reference_scale: Optional[float],
        reference_unit: str
    ) -> Dict[str, Any]:
        """Determine scale factor from OCR measurements or reference"""
        
        if reference_scale:
            # Use provided reference scale
            return {
                "scale_factor": reference_scale,
                "unit": reference_unit,
                "scale_description": f"1 {reference_unit} = {1/reference_scale:.2f} pixels"
            }
        
        if not measurements or not lines:
            # If no measurements found but we have lines, use a default scale
            # User can override manually
            if lines and reference_scale is None:
                return {
                    "scale_factor": None,
                    "unit": reference_unit,
                    "scale_description": "No scale reference found. Please provide a manual scale or ensure the drawing has dimension labels."
                }
            return {
                "scale_factor": None,
                "unit": reference_unit,
                "scale_description": "No scale reference found"
            }
        
        # Use first measurement as reference
        ref_measurement = measurements[0]
        ref_value = ref_measurement["value"]
        ref_unit = ref_measurement["unit"]
        
        # Find closest matching line
        if lines:
            # Use longest line as reference (most likely to be labeled)
            longest_line = max(lines, key=lambda x: x["length_pixels"])
            pixel_length = longest_line["length_pixels"]
            
            # Calculate scale: real_length / pixel_length
            scale_factor = ref_value / pixel_length
            
            return {
                "scale_factor": scale_factor,
                "unit": ref_unit,
                "scale_description": f"1 {ref_unit} = {1/scale_factor:.2f} pixels (based on {ref_value} {ref_unit})"
            }
        
        return {
            "scale_factor": None,
            "unit": reference_unit,
            "scale_description": "Could not determine scale"
        }
    
    def _calculate_triangle_sides(self, vertices: np.ndarray) -> List[float]:
        """Calculate side lengths of a triangle"""
        sides = []
        for i in range(3):
            p1 = vertices[i]
            p2 = vertices[(i + 1) % 3]
            side_length = np.linalg.norm(p2 - p1)
            sides.append(side_length)
        return sides
    
    def _calculate_rectangle_dimensions(self, vertices: np.ndarray) -> tuple:
        """Calculate width and height of a rectangle"""
        # Calculate distances between adjacent vertices
        distances = []
        for i in range(4):
            p1 = vertices[i]
            p2 = vertices[(i + 1) % 4]
            dist = np.linalg.norm(p2 - p1)
            distances.append(dist)
        
        # Width and height are the two unique distances
        unique_distances = sorted(set(distances))
        width = unique_distances[0] if len(unique_distances) > 0 else 0
        height = unique_distances[1] if len(unique_distances) > 1 else width
        
        return width, height

