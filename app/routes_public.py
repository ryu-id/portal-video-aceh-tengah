from flask import Blueprint, render_template, send_from_directory, request, send_file
import os

public_bp = Blueprint('public', __name__)


@public_bp.route('/')
def index():
    from app.models import Video, OPD
    from app import db

    config = __import__('flask').current_app.config

    # Featured videos
    featured = Video.query.filter_by(
        is_published=True, is_featured=True
    ).order_by(Video.created_at.desc()).limit(12).all()

    # Latest videos
    latest = Video.query.filter_by(
        is_published=True
    ).order_by(Video.created_at.desc()).limit(24).all()

    # OPD list with video counts
    opds = OPD.query.filter_by(aktif=True).order_by(OPD.nama).all()
    stats = []
    for opd in opds:
        count = Video.query.filter_by(
            is_published=True, opd_id=opd.id
        ).count()
        if count > 0:
            stats.append({'nama': opd.nama, 'kode': opd.kode, 'count': count})

    return render_template('public/index.html',
        featured=featured,
        videos=latest,
        opd_stats=stats,
        opds=opds,
        stats={
            'total_videos': Video.query.filter_by(is_published=True).count(),
            'total_opds': OPD.query.filter_by(aktif=True).count(),
            'total_views': db.session.query(db.func.sum(Video.views)).scalar() or 0,
        },
    )


@public_bp.route('/player/<int:vid>')
def player(vid):
    from app.models import Video, OPD

    video = Video.query.get_or_404(vid)
    if not video.is_published:
        return render_template('public/404.html'), 404

    # Increment view
    video.views = (video.views or 0) + 1
    db.session.commit()

    # Recommendations
    suggestions = Video.query.filter(
        Video.is_published == True,
        Video.id != vid,
        Video.opd_id == video.opd_id
    ).order_by(Video.created_at.desc()).limit(8).all()

    if len(suggestions) < 8:
        more = Video.query.filter(
            Video.is_published == True,
            Video.id != vid,
            Video.opd_id != video.opd_id
        ).order_by(Video.created_at.desc()).limit(8 - len(suggestions)).all()
        suggestions.extend(more)

    # All OPDs for navbar
    OPD = __import__('app.models', fromlist=['OPD']).OPD
    opds = OPD.query.filter_by(aktif=True).order_by(OPD.nama).all()

    return render_template('public/player.html',
        video=video,
        suggestions=suggestions,
        opds=opds,
        total_videos=Video.query.filter_by(is_published=True).count(),
    )


@public_bp.route('/opd/<kode>')
def opd_page(kode):
    from app.models import OPD, Video
    from flask import request
    from app import db

    opd = OPD.query.filter_by(kode=kode, aktif=True).first_or_404()
    
    page = request.args.get('page', 1, type=int)
    per_page = 24
    
    base_query = Video.query.filter_by(is_published=True, opd_id=opd.id)
    total_videos = base_query.count()
    total_pages = max(1, (total_videos + per_page - 1) // per_page)
    
    videos = base_query.order_by(Video.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    total_views = db.session.query(db.func.sum(Video.views)).filter(
        Video.is_published == True, Video.opd_id == opd.id
    ).scalar() or 0
    
    # Get all unique tags for this OPD
    all_tags = []
    for v in videos:
        if v.tags:
            all_tags.extend([t.strip() for t in v.tags.split(',') if t.strip()])
    video_tags = list(set(all_tags))[:5]

    return render_template('public/opd.html',
        opd=opd,
        videos=videos,
        total_videos=total_videos,
        total_pages=total_pages,
        page=page,
        total_views=total_views,
        video_tags=video_tags,
    )


@public_bp.route('/search')
def search():
    from flask import request
    from app.models import Video, OPD
    from app import db

    q = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = 24

    if q:
        search_term = f'%{q}%'
        query = Video.query.filter(
            Video.is_published == True,
            db.or_(
                Video.title.ilike(search_term),
                Video.description.ilike(search_term),
                Video.tags.ilike(search_term),
            )
        ).order_by(Video.created_at.desc())

        total = query.count()
        videos = query.offset((page - 1) * per_page).limit(per_page).all()
    else:
        videos = []
        total = 0

    total_pages = max(1, (total + per_page - 1) // per_page)

    return render_template('public/search.html',
        query=q,
        videos=videos,
        page=page,
        total_pages=total_pages,
        total=total,
        opds=OPD.query.filter_by(aktif=True).order_by(OPD.nama).all(),
    )


@public_bp.route('/videos/<filename>')
def serve_video(filename):
    from flask import current_app
    import mimetypes
    video_dir = current_app.config.get('VIDEO_DIR', os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'uploads', 'videos'))
    return send_from_directory(video_dir, filename, mimetype=mimetypes.guess_type(filename)[0] or 'video/mp4')


@public_bp.route('/thumbnails/<filename>')
def serve_thumb(filename):
    from flask import current_app
    thumb_dir = current_app.config.get('THUMBNAIL_DIR', os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'uploads', 'thumbnails'))
    return send_from_directory(thumb_dir, filename)
