from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class OPD(db.Model):
    __tablename__ = 'opds'

    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(50), unique=True, nullable=False, index=True)
    nama = db.Column(db.String(255), nullable=False)
    alamat = db.Column(db.Text, default='')
    logo = db.Column(db.String(255))
    website = db.Column(db.String(255))
    kontak = db.Column(db.String(100))
    deskripsi = db.Column(db.Text, default='')
    aktif = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relations
    videos = db.relationship('Video', backref='opd', lazy='dynamic')
    users = db.relationship('User', backref='opd', lazy='dynamic')

    def __repr__(self):
        return f'<OPD {self.kode}: {self.nama}>'

    def to_dict(self):
        return {
            'id': self.id,
            'kode': self.kode,
            'nama': self.nama,
            'alamat': self.alamat,
            'logo': self.logo,
            'website': self.website,
            'kontak': self.kontak,
            'deskripsi': self.deskripsi,
            'aktif': self.aktif,
            'video_count': self.videos.count() if hasattr(self, 'videos') else 0,
        }


class Video(db.Model):
    __tablename__ = 'videos'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text, default='')
    filename = db.Column(db.String(255))
    source_type = db.Column(db.String(20), default='local')  # local / embed
    source_url = db.Column(db.String(1024))
    embed_url = db.Column(db.String(1024))
    embed_type = db.Column(db.String(50))  # youtube / direct / etc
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

    def __repr__(self):
        return f'<Video {self.id}: {self.title}>'

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'thumbnail': self.thumbnail,
            'duration': self.duration,
            'views': self.views,
            'source_type': self.source_type,
            'embed_url': self.embed_url,
            'tags': self.tags.split(',') if self.tags else [],
            'kategori': self.kategori,
            'opd': self.opd.to_dict() if self.opd else None,
            'is_featured': self.is_featured,
            'is_published': self.is_published,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='viewer')  # super_admin / opd_admin / viewer
    opd_id = db.Column(db.Integer, db.ForeignKey('opds.id'), nullable=True)
    aktif = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

    @property
    def is_super_admin(self):
        return self.role == 'super_admin'

    @property
    def is_opd_admin(self):
        return self.role == 'opd_admin'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'aktif': self.aktif,
            'opd': self.opd.nama if self.opd else None,
        }
