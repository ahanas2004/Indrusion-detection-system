import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import requests
from utils import load_config

config = load_config()
EMAIL_CONFIG = config.get('email', {})
TELEGRAM_CONFIG = config.get('telegram', {})

def send_email(subject, body, image_path):
    """Sends an email with the captured image using Gmail."""
    sender_email = EMAIL_CONFIG.get('sender_email')
    sender_password = EMAIL_CONFIG.get('sender_password')
    recipient_email = EMAIL_CONFIG.get('recipient_email')

    if not all([sender_email, sender_password, recipient_email]):
        print("Error: Email configuration not complete in config.yaml.")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body))

        with open(image_path, 'rb') as img_file:
            img = MIMEImage(img_file.read(), name='intruder.jpg')
            msg.attach(img)

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        print(f"Email sent successfully to {recipient_email}")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_telegram_alert(message, image_path):
    """Sends a Telegram message with the captured image using a bot."""
    bot_token = TELEGRAM_CONFIG.get('bot_token')
    chat_id = TELEGRAM_CONFIG.get('chat_id')

    if not all([bot_token, chat_id]):
        print("Error: Telegram configuration not complete in config.yaml.")
        return False

    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
        with open(image_path, 'rb') as img:
            files = {'photo': img}
            data = {'chat_id': chat_id, 'caption': message}
            response = requests.post(url, files=files, data=data)
            response.raise_for_status() # Raise an exception for bad status codes
            print(f"Telegram alert sent successfully to chat ID {chat_id}")
            return True
    except requests.exceptions.RequestException as e:
        print(f"Error sending Telegram alert: {e}")
        return False

if __name__ == '__main__':
    # Example usage (requires email and Telegram to be configured)
    # Create a dummy image file named 'test_alert.jpg' in the root directory
    if EMAIL_CONFIG and EMAIL_CONFIG.get('sender_email'):
        send_email("Intrusion Attempt!", "A potential intrusion was detected.", "captured_images/test_alert.jpg")

    if TELEGRAM_CONFIG and TELEGRAM_CONFIG.get('bot_token'):
        send_telegram_alert("Intrusion Attempt Detected!", "captured_images/test_alert.jpg")