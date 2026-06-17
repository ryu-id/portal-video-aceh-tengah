"""Vercel serverless entry point — routes Flask requests through serverless function."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
app = create_app('production')

# Vercel needs 'app' as the WSGI callable (handlers for serverless)
handle = app.wsgi_app
