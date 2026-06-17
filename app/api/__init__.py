from flask import Blueprint

api_bp = Blueprint('api', __name__)


@api_bp.route('/health')
def health():
    from flask import jsonify
    return jsonify({'status': 'ok', 'service': 'Portal Video Aceh Tengah', 'version': '1.0.0'})


@api_bp.route('/videos')
def list_videos():
    from flask import jsonify, request
    from app.models import Video

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 24, type=int)
    search = request.args.get('search', '')
    opd_kode = request.args.get('opd', '')

    query = Video.query.filter_by(is_published=True)

    if search:
        q = f'%{search}%'
        query = query.filter(
            db.or_(
                Video.title.ilike(q),
                Video.description.ilike(q),
                Video.tags.ilike(q),
            )
        )

    if opd_kode:
        from app.models import OPD
        opd = OPD.query.filter_by(kode=opd_kode).first()
        if opd:
            query = query.filter_by(opd_id=opd.id)

    query = query.order_by(Video.created_at.desc())
    total = query.count()
    videos = query.offset((page - 1) * per_page).limit(per_page).all()

    return jsonify({
        'success': True,
        'data': [v.to_dict() for v in videos],
        'meta': {
            'page': page,
            'per_page': per_page,
            'total': total,
            'total_pages': max(1, (total + per_page - 1) // per_page),
        },
        'error': None,
    })


@api_bp.route('/videos/<int:vid>')
def get_video(vid):
    from flask import jsonify
    from app.models import Video

    video = Video.query.get_or_404(vid)
    return jsonify({
        'success': True,
        'data': video.to_dict(),
        'error': None,
    })


@api_bp.route('/opds')
def list_opds():
    from flask import jsonify
    from app.models import OPD

    opds = OPD.query.filter_by(aktif=True).order_by(OPD.nama).all()
    return jsonify({
        'success': True,
        'data': [o.to_dict() for o in opds],
        'error': None,
    })


@api_bp.route('/search')
def search():
    from flask import jsonify, request
    from app import db
    from app.models import Video

    q = request.args.get('q', '').strip()
    if not q:
        return jsonify({'success': True, 'data': [], 'error': None})

    search_term = f'%{q}%'
    videos = Video.query.filter(
        Video.is_published == True,
        db.or_(
            Video.title.ilike(search_term),
            Video.description.ilike(search_term),
            Video.tags.ilike(search_term),
        )
    ).order_by(Video.created_at.desc()).limit(20).all()

    return jsonify({
        'success': True,
        'data': [{
            'id': v.id,
            'title': v.title,
            'thumbnail': v.thumbnail,
            'duration': v.duration,
            'opd': v.opd.nama if v.opd else None,
        } for v in videos],
        'error': None,
    })


@api_bp.route('/videos/<int:vid>/view', methods=['POST'])
def increment_view(vid):
    from flask import jsonify
    from app.models import Video
    from app import db

    video = Video.query.get_or_404(vid)
    video.views = (video.views or 0) + 1
    db.session.commit()

    return jsonify({'success': True, 'data': {'views': video.views}, 'error': None})


from app import db
