import os
import uuid
from flask import current_app

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

def save_image(file):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    ext = file.filename.rsplit('.', 1)[-1].lower()
    unique_name = f"{uuid.uuid4()}.{ext}"

    file_path = os.path.join(UPLOAD_FOLDER, unique_name)
    file.save(file_path)

    return f"uploads/{unique_name}"


def delete_image(image_url):
    if not image_url:
        return
    
    file_name = os.path.basename(image_url)
    file_path = os.path.join(UPLOAD_FOLDER, file_name)

    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except OSError as e:
        current_app.logger.warning(f"Image not deleted: {e}")