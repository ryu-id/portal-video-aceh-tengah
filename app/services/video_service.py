"""
Layanan manajemen video — business logic untuk CRUD video,
termasuk upload file, generate thumbnail, dan ekstraksi metadata.
"""
import os
import uuid
import subprocess
import json
from urllib.parse import urlparse

from flask import current_app
from werkzeug.utils import secure_filename

from app import db
from app.models import Video


def process_upload(file):
    """
    Proses upload file video.
    Returns (safe_filename, thumbnail_name, metadata_dict) atau raise ValueError.
    """
    if not file or not file.filename:
        raise ValueError('Tidak ada file yang diupload')

    # Validasi ekstensi
    ext = os.path.splitext(file.filename)[1].lower()
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'.mp4', '.webm', '.mov'})
    if ext not in allowed:
        raise ValueError(f'Format {ext} tidak didukung. Gunakan: {", ".join(allowed)}')

    # Validasi ukuran
    max_size = current_app.config.get('MAX_CONTENT_LENGTH', 500 * 1024 * 1024)
    file.seek(0, 2)  # Seek to end
    size = file.tell()
    file.seek(0)  # Reset
    if size > max_size:
        raise ValueError(f'File terlalu besar. Maksimal {max_size // (1024*1024)}MB')

    # Simpan file
    safe_name = f"{uuid.uuid4().hex}{ext}"
    video_dir = current_app.config['VIDEO_DIR']
    os.makedirs(video_dir, exist_ok=True)
    file.save(os.path.join(video_dir, safe_name))

    # Generate thumbnail
    thumbnail = generate_thumbnail(safe_name)

    # Ekstrak metadata
    metadata = get_video_metadata(safe_name)

    return safe_name, thumbnail, metadata


def generate_thumbnail(filename, time_sec='00:00:01'):
    """
    Generate thumbnail dari video menggunakan ffmpeg.
    Returns nama file thumbnail atau None jika gagal.
    """
    video_dir = current_app.config['VIDEO_DIR']
    thumb_dir = current_app.config['THUMBNAIL_DIR']
    ffmpeg = current_app.config.get('FFMPEG_PATH', 'ffmpeg')

    thumb_name = f"{uuid.uuid4().hex}.jpg"
    thumb_path = os.path.join(thumb_dir, thumb_name)
    video_path = os.path.join(video_dir, filename)

    os.makedirs(thumb_dir, exist_ok=True)

    try:
        subprocess.run([
            ffmpeg, '-i', video_path,
            '-ss', time_sec,
            '-vframes', '1',
            '-vf', 'scale=480:-1',
            '-q:v', '5',
            '-y', thumb_path
        ], capture_output=True, timeout=30)

        return thumb_name if os.path.exists(thumb_path) else None
    except Exception:
        return None


def get_video_metadata(filename):
    """
    Ekstrak metadata video menggunakan ffprobe.
    Returns dict dengan duration, width, height, file_size, format.
    """
    video_dir = current_app.config['VIDEO_DIR']
    ffprobe = current_app.config.get('FFPROBE_PATH', 'ffprobe')
    video_path = os.path.join(video_dir, filename)

    metadata = {
        'duration': 0,
        'width': 0,
        'height': 0,
        'file_size': 0,
        'format': '',
    }

    try:
        # File size
        metadata['file_size'] = os.path.getsize(video_path)

        # ffprobe
        result = subprocess.run([
            ffprobe, '-v', 'quiet',
            '-print_format', 'json',
            '-show_format', '-show_streams', video_path
        ], capture_output=True, timeout=30)

        if result.returncode == 0:
            data = json.loads(result.stdout)
            fmt = data.get('format', {})
            metadata['duration'] = float(fmt.get('duration', 0))
            metadata['format'] = fmt.get('format_name', '')

            for s in data.get('streams', []):
                if s.get('codec_type') == 'video':
                    metadata['width'] = int(s.get('width', 0))
                    metadata['height'] = int(s.get('height', 0))
                    break
    except Exception:
        pass

    return metadata


def embed_from_url(url):
    """
    Konversi berbagai URL video ke format embed.
    Supports YouTube, Facebook, Instagram, TikTok.
    Returns (embed_url, embed_type).
    """
    parsed = urlparse(url)
    ext = os.path.splitext(parsed.path)[1].lower()

    # Direct video URL
    allowed = {'.mp4', '.webm', '.mov', '.avi', '.mkv', '.gif'}
    if ext in allowed:
        return url, 'direct'

    # ── YouTube ──
    if 'youtube.com' in parsed.netloc or 'youtu.be' in parsed.netloc:
        vid = None
        if 'v=' in parsed.query:
            vid = parsed.query.split('v=')[1].split('&')[0]
        elif 'youtu.be' in parsed.netloc:
            vid = parsed.path.strip('/')
        if vid:
            return f'https://www.youtube.com/embed/{vid}', 'youtube'
        # Handle shorts
        if '/shorts/' in parsed.path:
            vid = parsed.path.split('/shorts/')[1].split('/')[0].split('?')[0]
            if vid:
                return f'https://www.youtube.com/embed/{vid}', 'youtube'

    # ── Facebook ──
    if 'facebook.com' in parsed.netloc or 'fb.com' in parsed.netloc or 'fb.watch' in parsed.netloc:
        # Facebook oEmbed / plugin video
        clean_url = url.split('?')[0].split('#')[0]
        return f'https://www.facebook.com/plugins/video.php?href={clean_url}', 'facebook'

    # ── Instagram ──
    if 'instagram.com' in parsed.netloc or 'instagr.am' in parsed.netloc:
        # Extract shortcode from /p/SHORTCODE/ or /reel/SHORTCODE/
        import re
        match = re.search(r'/(?:p|reel|tv)/([A-Za-z0-9_-]+)', parsed.path)
        if match:
            return f'https://www.instagram.com/p/{match.group(1)}/embed/', 'instagram'

    # ── TikTok ──
    if 'tiktok.com' in parsed.netloc:
        # Extract video ID from /@user/video/VIDEO_ID or vm.tiktok.com/SHORTCODE
        import re
        # Full URL: https://www.tiktok.com/@user/video/1234567890
        match = re.search(r'/video/(\d+)', parsed.path)
        if match:
            return f'https://www.tiktok.com/embed/v2/{match.group(1)}', 'tiktok'
        # Short URL: https://vm.tiktok.com/SHORTCODE/
        if 'vm.tiktok.com' in parsed.netloc:
            return url, 'tiktok'

    return url, 'link'


def create_video(title, opd_id, source_type='local', source_url='',
                 tags='', kategori='', description='', file=None,
                 user_id=None):
    """
    Factory method untuk membuat video baru.
    Menangani upload lokal maupun embed eksternal.
    """
    filename = None
    thumbnail = None
    file_size = 0
    duration = 0
    width = 0
    height = 0
    fmt = ''
    embed_url = None
    embed_type = None

    if source_type == 'local' and file:
        # Proses upload
        filename, thumbnail, meta = process_upload(file)
        file_size = meta['file_size']
        duration = meta['duration']
        width = meta['width']
        height = meta['height']
        fmt = meta['format']
    elif source_type == 'embed' and source_url:
        # Proses embed
        embed_url, embed_type = embed_from_url(source_url)

    video = Video(
        title=title,
        description=description,
        filename=filename,
        source_type=source_type,
        source_url=source_url,
        embed_url=embed_url,
        embed_type=embed_type,
        thumbnail=thumbnail,
        file_size=file_size,
        duration=duration,
        width=width,
        height=height,
        format=fmt,
        tags=tags,
        kategori=kategori,
        opd_id=opd_id,
        user_id=user_id,
        is_published=True,
    )

    db.session.add(video)
    db.session.commit()

    return video
