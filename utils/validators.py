"""Input validation and secure file upload utilities."""
import os
import uuid
from PIL import Image
from werkzeug.utils import secure_filename
from config import Config


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


def save_uploaded_image(file, upload_folder=None):
    """
    Securely save and compress uploaded image.
    Returns (filename, filepath) or raises ValueError.
    """
    if not file or file.filename == '':
        raise ValueError('No file provided')

    if not allowed_file(file.filename):
        raise ValueError('Invalid file type. Allowed: PNG, JPG, JPEG, GIF, WEBP')

    upload_folder = upload_folder or Config.UPLOAD_FOLDER
    os.makedirs(upload_folder, exist_ok=True)

    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(upload_folder, filename)

    # Open and validate image
    try:
        img = Image.open(file.stream)
        img.verify()
        file.stream.seek(0)
        img = Image.open(file.stream)

        # Convert to RGB if necessary
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')

        # Resize if too large
        max_dim = Config.MAX_IMAGE_DIMENSION
        if max(img.size) > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

        # Save compressed
        save_path = filepath if ext != 'jpg' else filepath.replace('.jpg', '.jpg')
        if ext in ('jpg', 'jpeg'):
            img.save(save_path, 'JPEG', quality=85, optimize=True)
        elif ext == 'png':
            img.save(save_path, 'PNG', optimize=True)
        else:
            img.save(save_path)

        return filename, save_path

    except Exception as e:
        raise ValueError(f'Invalid image file: {str(e)}')


def sanitize_input(text, max_length=500):
    """Sanitize text input."""
    if not text:
        return ''
    text = str(text).strip()
    if len(text) > max_length:
        text = text[:max_length]
    # Remove potential script tags
    dangerous = ['<script', 'javascript:', 'onerror=', 'onclick=']
    text_lower = text.lower()
    for d in dangerous:
        if d in text_lower:
            text = text.replace(d, '')
    return text
