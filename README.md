# Intrusion Detection System (IDS)

An AI-powered Intrusion Detection System that uses face recognition to detect unauthorized access and sends real-time alerts via Email and Telegram.

## Features
- **Face Recognition**: Detects and recognizes authorized users.
- **Real-time Alerts**: Sends snapshots and logs via Telegram and Email upon intrusion detection.
- **Web Dashboard**: A Flask-based dashboard to view intrusion logs and captured images.
- **Firebase Integration**: Stores logs and images securely in the cloud.

## Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/ahanas2004/Indrusion-detection-system.git
   cd Indrusion-detection-system
   ```

2. **Configure Credentials**:
   - Copy `config/config.yaml.example` to `config/config.yaml`.
   - Fill in your Firebase, Email, and Telegram credentials in `config/config.yaml`.

3. **Install Dependencies**:
   ```bash
   pip install flask opencv-python face_recognition pyyaml pyrebase4
   ```
   *(Note: Ensure all required packages are installed as per your specific implementation.)*

4. **Run the Dashboard**:
   ```bash
   python web_dashboard/web_dashboard.py
   ```

5. **Run the Main System**:
   ```bash
   python main.py
   ```

## Project Structure
- `main.py`: The entry point for the detection system.
- `web_dashboard/`: Flask application for the monitoring UI.
- `face_data/`: Directory to store authorized face images.
- `config/`: Configuration files and templates.
- `utils.py`, `alert_utils.py`, `camera_feed.py`: Supporting modules for alerts, camera handling, and face recognition.

## License
MIT


---\n*Last updated: 2026-04-27*
