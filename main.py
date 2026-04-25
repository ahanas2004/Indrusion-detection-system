import cv2
import datetime
import os
import time
import json
from utils import load_config
from face_recognition import recognize_face
from alert_utils import send_email, send_telegram_alert

config = load_config()
CAPTURED_IMAGES_DIR = 'captured_images'
INTRUSION_LOG_FILE = 'intrusion_log.json'  # Local JSON log file
LOG_FILE = config['logging'].get('log_file', 'logs/intrusion.log')
MAX_FAILED_ATTEMPTS = config['intrusion'].get('max_failed_attempts', 3)

# Ensure the captured images directory exists
os.makedirs(CAPTURED_IMAGES_DIR, exist_ok=True)

failed_attempts_count = 0
last_attempt_time = None

def capture_and_process():
    """Captures an image, performs face recognition, alerts, logs locally to JSON, and saves image locally."""
    global failed_attempts_count
    global last_attempt_time

    timestamp = datetime.datetime.now()
    timestamp_str = timestamp.isoformat()
    safe_timestamp_str = timestamp_str.replace(":", "-").replace(".", "-")
    image_filename = f"intruder_{safe_timestamp_str}.jpg"
    image_path = os.path.join(CAPTURED_IMAGES_DIR, image_filename).replace('\\', '/')

    intrusion_data = {
        'timestamp': timestamp_str,
        'image_filename': image_filename,
        'status': 'Unknown'
    }

    cap = None
    try:
        cap = cv2.VideoCapture(0)  # 0 is usually the default webcam
        if not cap.isOpened():
            print("Error: Could not open webcam.")
            return

        ret, frame = cap.read()
        if not ret:
            print("Error: Could not capture frame.")
            return

        cv2.imwrite(image_path, frame)
        print(f"Image captured and saved locally: {image_path}")

        recognition_result, recognition_message = recognize_face(image_path)
        intrusion_data['status'] = recognition_message

        if not recognition_result:
            print(f"Unauthorized access attempt at {timestamp_str}")
            send_email("Intrusion Attempt Detected!", f"An unauthorized access attempt was detected at {timestamp_str}. Image attached.", image_path)
            send_telegram_alert(f"🚨 Intrusion Attempt Detected at {timestamp_str}!", image_path)

            failed_attempts_count += 1
            last_attempt_time = timestamp
            if failed_attempts_count >= MAX_FAILED_ATTEMPTS:
                print(f"Too many failed attempts ({failed_attempts_count}). Displaying warning (simulated lockdown).")
        else:
            print(f"Authorized access at {timestamp_str}")

        # Log intrusion data to JSON file
        with open(INTRUSION_LOG_FILE, 'a') as f:
            json.dump(intrusion_data, f)
            f.write('\n')  # Add a newline for easier reading

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if cap is not None:
            cap.release()

if __name__ == '__main__':
    print("Simulating activity...")
    capture_and_process()
    print("Process finished.")