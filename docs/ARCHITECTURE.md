# 🏗️ Arsitektur Sistem — Portal Video Aceh Tengah

**Versi:** 1.0.0
**Status:** Draft
**Tanggal:** 2026-06-14

---

## 1. Filosofi Arsitektur

Portal Video Aceh Tengah dibangun dengan filosofi **simple, maintainable, scalable**:

- **Simple**: Stack minimal (Flask + SQLAlchemy + Tailwind CSS) tanpa overhead framework berat
- **Maintainable**: Struktur modular dengan separation of concerns jelas (routes, services, models)
- **Scalable**: Dari SQLite (dev/single-user) ke PostgreSQL (multi-user/production) tanpa perubahan kode besar

Pola arsitektur: **Monolith-First dengan Modular Monolith** — semua dalam satu kodebase, tapi dipisah rapi per modul (api, models, services) sehingga mudah diekstrak ke microservices jika diperlukan.

---

## 2. Diagram Arsitektur

```
┌─────────────────────────────────────────────────────────┐
│                    Client (Browser)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │  Desktop  │  │  Mobile  │  │  Tablet  │  │   API    │ │
│  │  Web App  │  │  Web App │  │  Web App │  │ Consumer │ │
│  └─────┬────┘  └─────┬────┘  └─────┬────┘  └─────┬────┘ │
└────────┼──────────────┼──────────────┼──────────────┼─────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌─────────────────────────────────────────────────────────┐
│                   CDN / Reverse Proxy                      │
│              (Nginx / Cloudflare / Caddy)                  │
│     • Static file serving (CSS, JS, fonts, thumbs)        │
│     • Caching (Cache-Control immutable)                   │
│     • Gzip/Brotli compression                             │
│     • Rate limiting                                       │
└─────────────────────────┬─────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│               Flask Application (Gunicorn)                │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────┐  ┌─────────────────┐  ┌────────────┐  │
│  │  Middleware   │  │   Blueprints     │  │   Error     │  │
│  │ • CSRF       │  │ ┌──────────────┐│  │   Handler   │  │
│  │ • CORS       │  │ │ / → public   ││  │ • 404 custom│  │
│  │ • Rate Limit │  │ │ /admin → ... ││  │ • 500 custom│  │
│  │ • Auth       │  │ │ /api/ → ...  ││  │ • Logging   │  │
│  │ • Logging    │  │ └──────────────┘│  └────────────┘  │
│  └──────────────┘  └─────────────────┘                   │
│                                                           │
│  ┌────────────────────────────────────────────────────┐  │
│  │                  Services Layer                      │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐          │  │
│  │  │  Video   │  │   Media  │  │  Search  │  Auth    │  │
│  │  │ Service  │  │  Service │  │  Service │  Service │  │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘          │  │
│  └───────┼──────────────┼──────────────┼───────────────┘  │
│          │              │              │                   │
│  ┌───────┼──────────────┼──────────────┼───────────────┐  │
│  │       ▼              ▼              ▼               │  │
│  │              Models Layer (SQLAlchemy)                │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐          │  │
│  │  │  Video   │  │   OPD    │  │   User   │ Category │  │
│  │  │  Model   │  │   Model  │  │   Model  │  Model   │  │
│  │  └──────────┘  └──────────┘  └──────────┘          │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         │                                  │
└─────────────────────────┼──────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Database Layer                           │
│  ┌─────────────────────┐  ┌───────────────────────────┐  │
│  │  SQLite (dev)       │  │  PostgreSQL (production)  │  │
│  │  • WAL mode         │  │  • Connection pooling     │  │
│  │  • FTS5 search      │  │  • tsvector full-text     │  │
│  │  • Single file      │  │  • Replication ready      │  │
│  └─────────────────────┘  └───────────────────────────┘  │
│                                                           │
│  ┌─────────────────────────────────────────────────────┐ │
│  │  Filesystem                                           │ │
│  │  • /data/uploads/videos/    → file video             │ │
│  │  • /data/uploads/thumbnails/ → thumbnail gambar      │ │
│  │  • /data/db/               → database file            │ │
│  │  • /data/cache/            → cache temporary          │ │
│  └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Pola Desain

### 3.1 Application Factory

```python
def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config_map[config_name])

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    from app.api import api_bp
    from app.templates import public_bp, admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Error handlers
    register_error_handlers(app)

    return app
```

### 3.2 Repository Pattern (Services → Database)

Services layer bertindak sebagai **repository** — memisahkan business logic dari database access:

```python
class VideoService:
    @staticmethod
    def create(title, file, opd_id, **kwargs):
        # Business logic: validasi, proses file, simpan
        pass

    @staticmethod
    def search(query, page=1):
        # Full-text search dengan pagination
        pass

    @staticmethod
    def get_by_opd(opd_id, page=1):
        # Video milik OPD tertentu
        pass
```

### 3.3 Blueprint Routing

```
/                           → Public: Beranda
/player/<id>                → Public: Pemutar video
/opd/<kode>                 → Public: Halaman OPD
/search                     → Public: Pencarian
/admin                      → Admin: Dashboard (login required)
/admin/videos               → Admin: Manajemen video
/admin/opds                 → Admin: Manajemen OPD
/api/videos                 → API: CRUD video
/api/search                 → API: Pencarian
/api/upload                 → API: Upload video
/api/auth/login             → API: Login
```

---

## 4. Database Schema (SQLAlchemy)

### 4.1 Model Video

```python
class Video(db.Model):
    __tablename__ = 'videos'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text, default='')
    filename = db.Column(db.String(255))            # File lokal
    source_type = db.Column(db.String(20), default='local')  # local / embed
    source_url = db.Column(db.String(1024))          # URL asli
    embed_url = db.Column(db.String(1024))           # URL embed
    embed_type = db.Column(db.String(50))            # youtube / direct / dll
    thumbnail = db.Column(db.String(255))
    file_size = db.Column(db.BigInteger, default=0)
    duration = db.Column(db.Float, default=0)
    width = db.Column(db.Integer, default=0)
    height = db.Column(db.Integer, default=0)
    format = db.Column(db.String(20))
    model = db.Column(db.String(100), default='')
    prompt = db.Column(db.Text, default='')
    tags = db.Column(db.String(500), default='')
    kategori = db.Column(db.String(100), default='', index=True)

    # Foreign Keys
    opd_id = db.Column(db.Integer, db.ForeignKey('opds.id'), index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # Stats
    views = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)

    # Flags
    is_featured = db.Column(db.Boolean, default=False)
    is_published = db.Column(db.Boolean, default=True, index=True)
    is_nsfw = db.Column(db.Boolean, default=False)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relations
    opd = db.relationship('OPD', backref='videos', lazy='joined')
```

### 4.2 Model OPD

```python
class OPD(db.Model):
    __tablename__ = 'opds'

    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(50), unique=True, nullable=False, index=True)  # Kode OPD
    nama = db.Column(db.String(255), nullable=False)
    alamat = db.Column(db.Text, default='')
    logo = db.Column(db.String(255))
    website = db.Column(db.String(255))
    kontak = db.Column(db.String(100))
    deskripsi = db.Column(db.Text, default='')
    aktif = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

### 4.3 Model User

```python
class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='viewer')  # super_admin / opd_admin / viewer
    opd_id = db.Column(db.Integer, db.ForeignKey('opds.id'), nullable=True)
    aktif = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

---

## 5. API Design

### 5.1 RESTful API

| Method | Endpoint | Deskripsi | Auth |
|--------|----------|-----------|------|
| GET | `/api/videos` | List video (paginated) | - |
| GET | `/api/videos/<id>` | Detail video | - |
| POST | `/api/videos` | Tambah video | JWT |
| PUT | `/api/videos/<id>` | Update video | JWT |
| DELETE | `/api/videos/<id>` | Hapus video | JWT |
| GET | `/api/opds` | List OPD | - |
| GET | `/api/search?q=...` | Pencarian | - |
| POST | `/api/upload` | Upload file | JWT |
| POST | `/api/auth/login` | Login | - |
| POST | `/api/auth/logout` | Logout | JWT |

### 5.2 Response Format

```json
{
  "success": true,
  "data": { ... },
  "meta": {
    "page": 1,
    "per_page": 24,
    "total": 100,
    "total_pages": 5
  },
  "error": null
}
```

---

## 6. Keamanan

### 6.1 Layer Keamanan

```
[Internet] → [Nginx/Caddy] → [Flask App] → [Database]
    │             │               │             │
    │         SSL/TLS         CSRF Token     Parameterized
    │         Rate Limit      Auth Check     Queries
    │         WAF Rules       Input Valid    WAL Mode
    │         DDoS Protect    CORS Policy    Backup
```

### 6.2 Upload Security

```python
ALLOWED_EXTENSIONS = {'.mp4', '.webm', '.mov', '.avi', '.mkv'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB

def validate_video_upload(file):
    # 1. Cek ekstensi
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError('Format tidak didukung')

    # 2. Cek MIME type (server-side)
    mime = magic.from_buffer(file.read(2048), mime=True)
    if not mime.startswith('video/'):
        raise ValidationError('File bukan video')

    # 3. Sanitasi filename
    safe_name = f"{uuid.uuid4().hex}{ext}"

    # 4. Cek ukuran
    if file.content_length > MAX_FILE_SIZE:
        raise ValidationError('File terlalu besar')

    return safe_name
```

---

## 7. Performa

### 7.1 Caching Strategy

| Asset | Cache Duration | Strategy |
|-------|---------------|----------|
| Static CSS/JS | 30 hari | Cache-Control: immutable |
| Thumbnails | 7 hari | ETag + Cache-Control |
| Font files | 365 hari | Cache-Control: immutable |
| API responses | 60 detik | In-memory cache (cachelib) |
| Database queries | Per session | SQLAlchemy caching |

### 7.2 Image Optimization

```python
def generate_thumbnail(video_path, thumb_name, size='320x180'):
    subprocess.run([
        'ffmpeg', '-i', video_path,
        '-ss', '00:00:01',
        '-vframes', '1',
        '-vf', f'scale={size}',
        '-q:v', '5',           # Kualitas 5 (1=best, 31=worst)
        '-y', thumb_path
    ], capture_output=True, timeout=30)
```

### 7.3 Lazy Loading

```html
<img data-src="{{ video.thumbnail }}"
     src="/static/img/placeholder.jpg"
     class="lazy"
     loading="lazy"
     alt="{{ video.title }}">
```

---

## 8. Development Workflow

### 8.1 Setup Lokal

```bash
# Clone & masuk
git clone https://github.com/ryu-id/portal-video-aceh-tengah
cd portal-video-aceh-tengah

# Python venv
python -m venv venv
source venv/bin/activate  # atau venv\Scripts\activate (Windows)
pip install -r requirements-dev.txt

# Tailwind CSS
npm install
npx tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --watch

# Run
flask run --port 5002
```

### 8.2 Environment Variables (.env)

```env
FLASK_APP=app
FLASK_ENV=development
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///data/db/portal.db
UPLOAD_FOLDER=data/uploads
MAX_CONTENT_LENGTH=524288000
FFMPEG_PATH=ffmpeg
```

### 8.3 Testing

```bash
# Unit tests
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v

# Coverage
pytest --cov=app tests/ --cov-report=html
```

---

## 9. Deployment

### 9.1 Development
- `flask run --port 5002` dengan SQLite
- Tailwind watch mode untuk live reload
- localtunnel untuk akses remote

### 9.2 Production
```bash
# Build
pip install -r requirements.txt
npx tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --minify

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5002 "app:create_app('production')"

# Or Docker
docker-compose up -d
```

### 9.3 Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN apt-get update && apt-get install -y ffmpeg
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5002", "app:create_app('production')"]
```

---

## 10. Monitoring & Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler('data/logs/portal.log'),
        logging.StreamHandler()
    ]
)

# Metrics endpoint
@app.route('/api/health')
def health():
    return jsonify({
        'status': 'ok',
        'db': check_db_connection(),
        'disk': check_disk_space(),
        'uptime': get_uptime()
    })
```

---

## 11. Referensi

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy 2.0](https://docs.sqlalchemy.org/)
- [Tailwind CSS](https://tailwindcss.com/)
- [ffmpeg Documentation](https://ffmpeg.org/documentation.html)

---

*Dokumen arsitektur ini akan terus diperbarui seiring perkembangan sistem.*
