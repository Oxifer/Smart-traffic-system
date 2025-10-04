from flask import Flask, request, render_template_string
import os
import cv2  # Add this
import numpy as np  # Add this for imdecode
from detection import detect_traffic
from signals import suggest_signal_timings
from routes import suggest_alternate_route

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        file = request.files['file']
        if file:
            video_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(video_path)
            
            # Simple detection: Just process first few frames to avoid timeout
            congestion, accident, vehicle_count = detect_traffic(video_path)
            
            result = f"Congestion: {congestion}, Accident: {accident}, Vehicles: {vehicle_count}<br>"
            
            if congestion or accident:
                timings = suggest_signal_timings(vehicle_count)
                result += f"Suggested Signal Timings: {timings}<br>"
                suggest_alternate_route(congested=congestion)
                result += "Alternate route map saved to 'route_map.html'. Open in browser.<br>"
            
            # Optional: Clean up uploaded file
            os.remove(video_path)
            
            return result
    
    return '''
    <h1>Smart Traffic Management System</h1>
    <p>Upload a traffic video to analyze congestion, accidents, suggest signals, and routes.</p>
    <form method="post" enctype="multipart/form-data">
        <input type="file" name="file" accept=".mp4,.avi">
        <input type="submit" value="Analyze">
    </form>
    '''

if __name__ == '__main__':
    app.run(debug=True)