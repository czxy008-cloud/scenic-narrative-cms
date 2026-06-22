import os
import hashlib
import uuid
from datetime import datetime
from django.core.files.uploadedfile import UploadedFile
from django.conf import settings
from PIL import Image
import io


def generate_file_hash(file_obj):
    md5 = hashlib.md5()
    if isinstance(file_obj, UploadedFile):
        for chunk in file_obj.chunks():
            md5.update(chunk)
        file_obj.seek(0)
    else:
        file_obj.seek(0)
        for chunk in iter(lambda: file_obj.read(8192), b''):
            md5.update(chunk)
        file_obj.seek(0)
    return md5.hexdigest()


def get_upload_path(instance, filename, media_type='misc'):
    ext = os.path.splitext(filename)[1].lower()
    new_filename = f'{uuid.uuid4().hex}{ext}'
    today = datetime.now()
    return f'media/{media_type}/{today.year}/{today.month:02d}/{today.day:02d}/{new_filename}'


def detect_media_type(mime_type, filename):
    if not mime_type:
        ext = os.path.splitext(filename)[1].lower()
        mime_map = {
            '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
            '.gif': 'image/gif', '.webp': 'image/webp',
            '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.ogg': 'audio/ogg',
            '.mp4': 'video/mp4', '.webm': 'video/webm', '.mov': 'video/quicktime',
        }
        mime_type = mime_map.get(ext, 'application/octet-stream')

    if mime_type.startswith('image/'):
        return 'image'
    elif mime_type.startswith('audio/'):
        return 'audio'
    elif mime_type.startswith('video/'):
        return 'video'
    return None


def validate_file_size(media_type, file_size):
    config = settings.UPLOAD_CONFIG
    if media_type == 'image':
        return file_size <= config['MAX_IMAGE_SIZE']
    elif media_type == 'audio':
        return file_size <= config['MAX_AUDIO_SIZE']
    elif media_type == 'video':
        return file_size <= config['MAX_VIDEO_SIZE']
    return False


def validate_mime_type(media_type, mime_type):
    config = settings.UPLOAD_CONFIG
    if media_type == 'image':
        return mime_type in config['IMAGE_TYPES']
    elif media_type == 'audio':
        return mime_type in config['AUDIO_TYPES']
    elif media_type == 'video':
        return mime_type in config['VIDEO_TYPES']
    return False


def compress_image(image_file, quality=None, max_width=1920, max_height=1080):
    if quality is None:
        quality = settings.UPLOAD_CONFIG.get('COMPRESS_QUALITY', 85)

    try:
        img = Image.open(image_file)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')

        orig_w, orig_h = img.size
        ratio = min(max_width / orig_w, max_height / orig_h, 1.0)
        if ratio < 1.0:
            new_w, new_h = int(orig_w * ratio), int(orig_h * ratio)
            img = img.resize((new_w, new_h), Image.LANCZOS)

        output = io.BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        output.seek(0)
        return output, img.size
    except Exception as e:
        image_file.seek(0)
        return image_file, None


def generate_thumbnail(image_file, size=None):
    if size is None:
        size = settings.UPLOAD_CONFIG.get('THUMBNAIL_SIZE', (300, 300))

    try:
        img = Image.open(image_file)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')

        img.thumbnail(size, Image.LANCZOS)

        output = io.BytesIO()
        img.save(output, format='JPEG', quality=80, optimize=True)
        output.seek(0)
        return output
    except Exception:
        return None


def format_file_size(bytes_size):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f'{bytes_size:.2f} {unit}'
        bytes_size /= 1024.0
    return f'{bytes_size:.2f} PB'
