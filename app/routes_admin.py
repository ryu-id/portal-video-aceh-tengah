from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
@login_required
def dashboard():
    from app.models import Video, OPD, User
    from app import db

    total_videos = Video.query.count()
    published_videos = Video.query.filter_by(is_published=True).count()
    total_opds = OPD.query.count()
    total_views = db.session.query(db.func.sum(Video.views)).scalar() or 0
    recent_videos = Video.query.order_by(Video.created_at.desc()).limit(10).all()

    return render_template('admin/dashboard.html',
        total_videos=total_videos,
        published_videos=published_videos,
        total_opds=total_opds,
        total_views=total_views,
        recent_videos=recent_videos,
    )


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        from app.models import User

        username = request.form.get('username', '')
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username, aktif=True).first()

        if user and user.check_password(password):
            login_user(user)
            user.last_login = __import__('datetime').datetime.utcnow()
            from app import db
            db.session.commit()
            flash(f'Selamat datang, {user.username}!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Username atau password salah', 'error')

    return render_template('admin/login.html')


@admin_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Anda telah logout', 'info')
    return redirect(url_for('public.index'))


@admin_bp.route('/videos')
@login_required
def manage_videos():
    from app.models import Video
    page = request.args.get('page', 1, type=int)
    per_page = 24

    query = Video.query.order_by(Video.created_at.desc())
    if not current_user.is_super_admin:
        query = query.filter_by(opd_id=current_user.opd_id)

    total = query.count()
    videos = query.offset((page - 1) * per_page).limit(per_page).all()
    total_pages = max(1, (total + per_page - 1) // per_page)

    return render_template('admin/videos.html',
        videos=videos,
        page=page,
        total_pages=total_pages,
    )


@admin_bp.route('/videos/tambah', methods=['GET', 'POST'])
@login_required
def add_video():
    from app.models import OPD

    if request.method == 'POST':
        from app.models import Video
        from app import db
        from app.services.media_service import process_upload
        from app.services.video_service import create_video

        try:
            video = create_video(
                title=request.form.get('title', 'Untitled'),
                description=request.form.get('description', ''),
                opd_id=request.form.get('opd_id', current_user.opd_id),
                source_type=request.form.get('source_type', 'local'),
                source_url=request.form.get('source_url', ''),
                tags=request.form.get('tags', ''),
                kategori=request.form.get('kategori', ''),
                file=request.files.get('video_file'),
                user_id=current_user.id,
            )
            flash(f'Video "{video.title}" berhasil ditambahkan!', 'success')
            return redirect(url_for('admin.manage_videos'))
        except ValueError as e:
            flash(str(e), 'error')

    opds = OPD.query.filter_by(aktif=True).all()
    return render_template('admin/add_video.html', opds=opds)
