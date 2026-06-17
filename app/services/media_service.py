"""
Layanan media — ffmpeg wrapper untuk processing video.
"""
import os
import subprocess
import json
from flask import current_app


def has_ffmpeg():
    """Cek apakah ffmpeg tersedia di system."""
    ffmpeg = current_app.config.get('FFMPEG_PATH', 'ffmpeg')
    try:
        subprocess.run([ffmpeg, '-version'], capture_output=True, timeout=5)
        return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def get_ffmpeg_version():
    """Dapatkan versi ffmpeg."""
    ffmpeg = current_app.config.get('FFMPEG_PATH', 'ffmpeg')
    try:
        result = subprocess.run(
            [ffmpeg, '-version'],
            capture_output=True, text=True, timeout=5
        )
        return result.stdout.split('\n')[0] if result.stdout else 'unknown'
    except Exception:
        return 'not found'


def convert_to_hls(filename, output_dir):
    """
    Konversi video ke HLS format untuk streaming adaptive.
    Menghasilkan .m3u8 dan .ts segments.
    """
    video_dir = current_app.config['VIDEO_DIR']
    ffmpeg = current_app.config.get('FFMPEG_PATH', 'ffmpeg')
    input_path = os.path.join(video_dir, filename)
    output_path = os.path.join(output_dir, f'{os.path.splitext(filename)[0]}.m3u8')

    os.makedirs(output_dir, exist_ok=True)

    try:
        subprocess.run([
            ffmpeg, '-i', input_path,
            '-profile:v', 'baseline',
            '-level', '3.0',
            '-start_number', '0',
            '-hls_time', '10',
            '-hls_list_size', '0',
            '-f', 'hls',
            output_path
        ], capture_output=True, timeout=300)
        return output_path
    except Exception:
        return None
