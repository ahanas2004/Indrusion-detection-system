import cv2
import threading
from flask_socketio import emit
from app import socketio
import base64
import time
import os
import datetime
import json
from app.face_recognition_module import recognize_face  # Adjusted import
from app.alert_utils import send_email, send_telegram_alert  # Adjusted import
from app.utils import load_config  # Adjusted import

config = load_config()
if config:
    CAPTURED_IMAGES_DIR = config['camera'].get('captured_images_dir', 'captured_images')
    INTRUSION_LOG_FILE = config['camera'].get('intrusion_log_file', 'data/logs.json')  # Adjusted path
    MAX_FAILED_ATTEMPTS = config['intrusion'].get('max_failed_attempts', 3)
else:
    CAPTURED_IMAGES_DIR = 'captured_images'
    INTRUSION_LOG_FILE = 'data/logs.json'
    MAX_FAILED_ATTEMPTS = 3

os.makedirs(CAPTURED_IMAGES_DIR, exist_ok=True)  # Ensure directory exists

class CameraFeed:
    def __init__(self):
        self.cap = None
        self.thread = None
        self.running = False
        self.failed_attempts_count = 0
        self.last_attempt_time = None

    def start(self):
        self.cap = cv2.VideoCapture(0)  # Use 0 for default camera, adjust if needed
        if not self.cap.isOpened():
            print("Error: Could not open camera.")
            return
        self.running = True
        self.thread = threading.Thread(target=self._capture_and_process)  # Renamed thread function
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join()
        if self.cap and self.cap.isOpened():
            self.cap.release()

    def _capture_and_process(self):  # Renamed function
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                break

            timestamp = datetime.datetime.now()
            timestamp_str = timestamp.isoformat()
            safe_timestamp_str = timestamp_str.replace(":", "-").replace(".", "-")
            image_filename = f"intruder_{safe_timestamp_str}.jpg"
            image_path = os.path.join(CAPTURED_IMAGES_DIR, image_filename).replace('\\', '/')

            intrusion_data = {
                'timestamp': timestamp_str,
                'image_filename': image_filename,
                'status': 'Unknown',
                'recognized_name': 'Unknown',
                'mood': 'Unknown',
                'face_covered': 'Unknown'
            }

            try:
                # Perform face recognition
                recognition_result, recognized_name, recognition_message = recognize_face(frame)
                intrusion_data['status'] = recognition_message
                intrusion_data['recognized_name'] = recognized_name

                if recognition_result:
                    intrusion_data['status'] = f"Authorized: {recognized_name} - Access Granted"
                    print(f"Authorized access: {recognized_name} at {timestamp_str}")
                    #  No need to send alerts for authorized access in this scenario
                else:
                    intrusion_data['status'] = f"Guest Detected: {recognition_message}"
                    print(f"Guest detected at {timestamp_str}")
                    send_telegram_alert(f"⚠️ Guest Detected at {timestamp_str}!", image_path)  # Alert for guests
                    send_email("Guest Detected", f"A guest was detected at {timestamp_str}. Image attached.", image_path)

                # Simulate mood and face covered detection (replace with actual logic if available)
                #  For demonstration, let's randomly assign these
                import random
                moods = ['Happy', 'Neutral', 'Sad', 'Angry', 'Surprised', 'Fear']
                face_covered_options = ['Yes', 'No', 'Partial']
                intrusion_data['mood'] = random.choice(moods)
                intrusion_data['face_covered'] = random.choice(face_covered_options)

                # Log intrusion data to JSON file
                self._log_intrusion(intrusion_data)

                # Send frame to the web interface
                _, buffer = cv2.imencode('.jpg', frame)
                frame_base64 = base64.b64encode(buffer).decode('utf-8')
                emit('video_frame', {'image': frame_base64}, namespace='/video')

            except Exception as e:
                print(f"Error processing frame: {e}")
                intrusion_data['status'] = f"Error: {e}"
                self._log_intrusion(intrusion_data)  # Log even errors

    def _log_intrusion(self, data):
        """Logs intrusion data to the JSON file."""
        try:
            with open(INTRUSION_LOG_FILE, 'a') as f:
                json.dump(data, f)
                f.write('\n')
        except Exception as e:
            print(f"Error writing to log file: {e}")

camera_feed = CameraFeed()

@socketio.on('connect', namespace='/video')
def connect():
    print('Client connected')
    if not camera_feed.running:
        camera_feed.start()

@socketio.on('disconnect', namespace='/video')
def disconnect():
    print('Client disconnected')
    if camera_feed.running:
        camera_feed.stop()

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0')