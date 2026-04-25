import cv2
import os
import datetime
import numpy as np
from utils import load_config

config = load_config()
AUTHORIZED_FACE_PATH = config['face_recognition'].get('authorized_face_path', 'face_data/authorized_user.jpg')
RECOGNITION_THRESHOLD = config['face_recognition'].get('recognition_threshold', 0.6)

try:
    authorized_image = cv2.imread(AUTHORIZED_FACE_PATH)
    if authorized_image is None:
        print(f"Error: Could not load authorized face image from {AUTHORIZED_FACE_PATH}")
        authorized_face_encoding = None
    else:
        authorized_face_gray = cv2.cvtColor(authorized_image, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        authorized_faces = face_cascade.detectMultiScale(authorized_face_gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        if len(authorized_faces) > 0:
            (x, y, w, h) = authorized_faces[0]
            authorized_face_roi = authorized_face_gray[y:y + h, x:x + w]
            authorized_face_resized = cv2.resize(authorized_face_roi, (128, 128)) # Standard size for comparison
            authorized_face_encoding = authorized_face_resized.flatten() / 255.0 # Normalize
        else:
            print("Warning: No face detected in the authorized user image.")
            authorized_face_encoding = None
except Exception as e:
    print(f"Error loading or processing authorized face image: {e}")
    authorized_face_encoding = None

def recognize_face(image_path):
    """Performs basic face recognition by comparing against the authorized face."""
    if authorized_face_encoding is None:
        return False, "No authorized face data available."

    try:
        image_path = image_path.replace('\\', '/') # Ensure forward slashes
        image_path = os.path.abspath(image_path)   # Get the absolute path
        input_image = cv2.imread(image_path)
        if input_image is None:
            return False, "Could not load captured image."
        input_gray = cv2.cvtColor(input_image, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        input_faces = face_cascade.detectMultiScale(input_gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

        if len(input_faces) > 0:
            (x, y, w, h) = input_faces[0]
            input_face_roi = input_gray[y:y + h, x:x + w]
            input_face_resized = cv2.resize(input_face_roi, (128, 128))
            input_face_encoding = input_face_resized.flatten() / 255.0

            # Simple comparison using Euclidean distance
            distance = np.linalg.norm(authorized_face_encoding - input_face_encoding)
            similarity = 1 - (distance / np.sqrt(authorized_face_encoding.shape[0])) # Normalize to 0-1

            if similarity > RECOGNITION_THRESHOLD:
                return True, "Face recognized as authorized."
            else:
                return False, f"Face not recognized (similarity: {similarity:.2f})."
        else:
            return False, "No face detected in the captured image."

    except Exception as e:
        return False, f"Error during face recognition: {e}"

if __name__ == '__main__':
    # Example usage (requires an image in captured_images folder)
    # Place a test image (e.g., test_intruder.jpg) in the captured_images folder
    test_image_path = 'captured_images/test_intruder.jpg'
    recognition_result, message = recognize_face(test_image_path)
    print(f"Recognition Result: {recognition_result}, Message: {message}")