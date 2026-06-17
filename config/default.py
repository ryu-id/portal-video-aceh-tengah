import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Flask
SECRET_KEY = os.environ.get('SECRET_KEY', 'portal-video-aceh-tengah-default-key')
DEBUG = True

# Database
SQLALCHEMY_DATABASE_URI = os.environ.get(
    'DATABASE_URL',
    f'sqlite:///{os.path.join(BASE_DIR, "data", "db", "portal.db")}'
)
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Paths
VIDEO_DIR = os.path.join(BASE_DIR, 'data', 'uploads', 'videos')
THUMBNAIL_DIR = os.path.join(BASE_DIR, 'data', 'uploads', 'thumbnails')
CACHE_DIR = os.path.join(BASE_DIR, 'data', 'cache')
LOG_DIR = os.path.join(BASE_DIR, 'data', 'logs')

# Upload
ALLOWED_EXTENSIONS = {'.mp4', '.webm', '.mov', '.avi', '.mkv'}
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB

# ffmpeg
FFMPEG_PATH = os.environ.get('FFMPEG_PATH', 'ffmpeg')
FFPROBE_PATH = os.environ.get('FFPROBE_PATH', 'ffprobe')

# Pagination
VIDEOS_PER_PAGE = 24
OPDS_PER_PAGE = 20
USERS_PER_PAGE = 20

# Cache
SEND_FILE_MAX_AGE_DEFAULT = 86400 * 30  # 30 hari
CACHE_TYPE = 'simple'
