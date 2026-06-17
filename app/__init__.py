from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_compress import Compress

db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
compress = Compress()


def create_app(config_name='default'):
    app = Flask(__name__)

    # Load config
    from config import default as default_config
    app.config.from_object(default_config)

    if config_name == 'production':
        from config import production as prod_config
        app.config.from_object(prod_config)

    # Init extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    compress.init_app(app)

    # Login config
    login_manager.login_view = 'admin.login'
    login_manager.login_message = 'Silakan login terlebih dahulu'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))

    # Register blueprints
    from app.api import api_bp
    from app.routes_public import public_bp
    from app.routes_admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Error handlers
    register_error_handlers(app)

    # Jinja globals
    from datetime import datetime

    @app.context_processor
    def inject_globals():
        from app.models import OPD
        opds = OPD.query.filter_by(aktif=True).order_by(OPD.nama).all()
        
        # Categorize for dropdown
        opd_cats = {
            'Dinas': [],
            'Badan / Lembaga': [],
            'Sekretariat': [],
            'Kecamatan': [],
        }
        for o in opds:
            if o.kode.startswith('SET'):
                opd_cats['Sekretariat'].append(o)
            elif o.kode.startswith('KEC'):
                opd_cats['Kecamatan'].append(o)
            elif o.kode.startswith('DIS'):
                opd_cats['Dinas'].append(o)
            else:
                opd_cats['Badan / Lembaga'].append(o)
        
        return {
            'app_name': 'Portal Video Aceh Tengah',
            'app_version': '1.0.0',
            'now': datetime.utcnow,
            'opds': opds,
            'opd_sekretariat': opd_cats['Sekretariat'],
            'opd_dinas': opd_cats['Dinas'],
            'opd_badan': opd_cats['Badan / Lembaga'],
            'opd_kecamatan': opd_cats['Kecamatan'],
        }

    return app


def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template('public/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template('public/500.html'), 500

    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template
        return render_template('public/403.html'), 403
