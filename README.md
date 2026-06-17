# Portal Video Aceh Tengah 🎬

Platform video portal berbasis web untuk Pemerintah Kabupaten Aceh Tengah.

> **Status**: Development (MVP)
> **Stack**: Flask 3.x + SQLAlchemy 2.x + Tailwind CSS 4.x

---

## ✨ Fitur Utama

- 📹 Upload & streaming video lokal (MP4, WebM, MOV)
- 🔗 Embed video dari YouTube & platform eksternal
- 🏢 Kategorisasi per OPD (Organisasi Perangkat Daerah)
- 🔍 Pencarian full-text dengan filter
- 👑 Admin panel dengan role-based access (Super Admin, Admin OPD)
- 📱 Responsive design (mobile-first)
- 🎨 Dark theme dengan glassmorphism UI
- ⚡ Performa tinggi (compiled CSS, font self-hosted, lazy loading)

---

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/ryu-id/portal-video-aceh-tengah
cd portal-video-aceh-tengah

# 2. Python venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

pip install -r requirements-dev.txt

# 3. Setup Tailwind
npm install
npx tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css

# 4. Init database
python scripts/init_db.py

# 5. Run
flask run --port 5002
```

Buka **http://localhost:5002** di browser.

---

## 📁 Struktur Proyek

```
portal-video-aceh-tengah/
├── app/                  # Aplikasi utama
│   ├── api/              # REST API endpoints
│   ├── models/           # SQLAlchemy models
│   ├── services/         # Business logic layer
│   ├── templates/        # Jinja2 templates
│   ├── static/           # CSS, JS, fonts, images
│   ├── routes_public.py  # Halaman publik
│   └── routes_admin.py   # Halaman admin
├── config/               # Config (default/dev/prod)
├── data/                 # Runtime data (db, uploads, cache)
├── docs/                 # Dokumentasi
├── scripts/              # Utility scripts
├── tests/                # Unit & integration tests
├── deploy/               # Deployment configs
├── PRD.md                # Product Requirements
└── docs/ARCHITECTURE.md  # Arsitektur sistem
```

---

## 🔧 Requirements

- Python 3.10+
- Node.js 18+ (untuk Tailwind CSS build)
- ffmpeg (untuk thumbnail generator)

---

## 🌐 Remote Access (Development)

```bash
npx localtunnel --port 5002 --subdomain aceh-tengah-video
```

Atau via Cloudflare Tunnel (recommended untuk production):
```bash
cloudflared tunnel --url http://localhost:5002
```

---

## 🐳 Deployment

```bash
# Docker
docker-compose -f deploy/docker-compose.yml up -d

# Manual dengan Gunicorn
gunicorn -w 4 -b 0.0.0.0:5002 "app:create_app('production')"
```

---

## 📄 Lisensi

Hak Cipta © 2026 Pemerintah Kabupaten Aceh Tengah.
Dikembangkan oleh Tim IT OPD Aceh Tengah.
