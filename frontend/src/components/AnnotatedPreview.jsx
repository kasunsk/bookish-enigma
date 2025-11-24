import { useEffect, useRef, useState } from 'react';

const AnnotatedPreview = ({ imageUrl, annotations, measurements }) => {
  const canvasRef = useRef(null);
  const [imageLoaded, setImageLoaded] = useState(false);

  useEffect(() => {
    if (!imageUrl || !canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const img = new Image();
    img.crossOrigin = 'anonymous';

    img.onload = () => {
      // Set canvas size to match image (with max constraints for display)
      const maxWidth = 800;
      const maxHeight = 600;
      let displayWidth = img.width;
      let displayHeight = img.height;

      if (displayWidth > maxWidth) {
        displayHeight = (displayHeight * maxWidth) / displayWidth;
        displayWidth = maxWidth;
      }
      if (displayHeight > maxHeight) {
        displayWidth = (displayWidth * maxHeight) / displayHeight;
        displayHeight = maxHeight;
      }

      canvas.width = displayWidth;
      canvas.height = displayHeight;

      // Draw image scaled to display size
      ctx.drawImage(img, 0, 0, displayWidth, displayHeight);

      // Calculate scale factors
      const scaleX = displayWidth / img.width;
      const scaleY = displayHeight / img.height;

      // Draw annotations
      if (annotations && annotations.length > 0) {
        annotations.forEach((annotation) => {
          if (annotation.type === 'line') {
            const { start, end, label } = annotation;
            
            // Scale coordinates
            const scaledStartX = start[0] * scaleX;
            const scaledStartY = start[1] * scaleY;
            const scaledEndX = end[0] * scaleX;
            const scaledEndY = end[1] * scaleY;
            
            // Draw line
            ctx.strokeStyle = '#3B82F6';
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(scaledStartX, scaledStartY);
            ctx.lineTo(scaledEndX, scaledEndY);
            ctx.stroke();

            // Draw label background
            const midX = (scaledStartX + scaledEndX) / 2;
            const midY = (scaledStartY + scaledEndY) / 2;
            
            ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
            ctx.fillRect(midX - 40, midY - 20, 80, 20);
            
            // Draw label text
            ctx.fillStyle = '#3B82F6';
            ctx.font = '12px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(label, midX, midY - 5);
          }
        });
      }

      setImageLoaded(true);
    };

    img.onerror = () => {
      setImageLoaded(false);
    };

    img.src = imageUrl;
  }, [imageUrl, annotations]);

  if (!imageUrl) {
    return (
      <div className="bg-gray-100 rounded-lg p-8 text-center text-gray-500">
        No image to display
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-4">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">Annotated Drawing</h3>
      <div className="border border-gray-200 rounded-lg overflow-hidden bg-gray-50 flex items-center justify-center">
        <canvas
          ref={canvasRef}
          className="max-w-full h-auto"
          style={{ display: 'block' }}
        />
      </div>
      {!imageLoaded && (
        <div className="text-center text-gray-500 py-4">Loading image...</div>
      )}
    </div>
  );
};

export default AnnotatedPreview;

