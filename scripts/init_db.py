#!/usr/bin/env python3
"""
Inisialisasi database Portal Video Aceh Tengah.
Buat tabel-tabel dan seed data awal.

Usage:
    python scripts/init_db.py
"""
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import User


def init_database():
    app = create_app('development')

    with app.app_context():
        # Buat direktori yang diperlukan
        for d in ['data/db', 'data/uploads/videos', 'data/uploads/thumbnails',
                  'data/cache', 'data/logs']:
            os.makedirs(os.path.join(app.root_path, '..', d), exist_ok=True)

        # Buat tabel
        db.create_all()
        print('✓ Tabel database berhasil dibuat')

        # Buat super admin default jika belum ada
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@acehtengahkab.go.id',
                role='super_admin',
                aktif=True,
            )
            admin.set_password('admin123')  # Ganti di production!
            db.session.add(admin)
            db.session.commit()
            print('✓ User super admin default dibuat (admin / admin123)')
        else:
            print('• User super admin sudah ada (admin / admin123)')

        print('\n✅ Database siap digunakan!')
        print(f'   SQLite: {app.config["SQLALCHEMY_DATABASE_URI"]}')


if __name__ == '__main__':
    init_database()
