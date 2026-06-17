import os
from config.default import *

# Production overrides
DEBUG = False
SECRET_KEY = os.environ.get('SECRET_KEY', 'change-this-in-production')

# Use PostgreSQL in production (Vercel uses this env var)
SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', SQLALCHEMY_DATABASE_URI)

# Stricter upload limits
MAX_CONTENT_LENGTH = 200 * 1024 * 1024  # 200MB
