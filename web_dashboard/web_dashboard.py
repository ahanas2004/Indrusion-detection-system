import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from flask import Flask, render_template
import json

app = Flask(__name__)
CAPTURED_IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'captured_images')
INTRUSION_LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'intrusion_log.json')

@app.route('/')
def index():
    intrusion_logs = []
    if os.path.exists(INTRUSION_LOG_FILE):
        with open(INTRUSION_LOG_FILE, 'r') as f:
            for line in f:
                try:
                    log_entry = json.loads(line.strip())
                    intrusion_logs.append(log_entry)
                except json.JSONDecodeError:
                    print(f"Error decoding JSON: {line}")
    intrusion_logs.reverse()  # Show latest first
    return render_template('index.html', logs=intrusion_logs)

@app.route('/images/<filename>')
def get_image(filename):
    image_path = os.path.join(CAPTURED_IMAGES_DIR, filename)
    if os.path.exists(image_path):
        with open(image_path, 'rb') as f:
            return f.read(), 200, {'Content-Type': 'image/jpeg'}
    else:
        return 'Image not found', 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')