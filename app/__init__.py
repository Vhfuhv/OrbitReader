import os
import sys
from flask import Flask, send_from_directory
from flask_cors import CORS
from app.config import Config
from app.extensions import db, scheduler


def _resource_path(*parts):
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, *parts)
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), *parts)


def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    sqlite_database_path = app.config.get('SQLITE_DATABASE_PATH')
    is_first_run_database = (
        not os.environ.get('DATABASE_URL')
        and sqlite_database_path
        and not os.path.exists(sqlite_database_path)
    )

    CORS(app)
    db.init_app(app)

    # 注册蓝图
    from app.routes.feeds import feeds_bp
    from app.routes.articles import articles_bp
    from app.routes.opml import opml_bp

    app.register_blueprint(feeds_bp, url_prefix='/api/feeds')
    app.register_blueprint(articles_bp, url_prefix='/api/articles')
    app.register_blueprint(opml_bp, url_prefix='/api/opml')

    # 前端静态文件服务
    frontend_dir = _resource_path('frontend')

    @app.route('/')
    def index():
        return send_from_directory(frontend_dir, 'index.html')

    @app.route('/<path:path>')
    def serve_static(path):
        return send_from_directory(frontend_dir, path)

    # 创建数据库表
    with app.app_context():
        db.create_all()
        if is_first_run_database:
            from app.services.default_feeds import seed_default_feeds
            seed_default_feeds(app)

    # 启动定时任务（避免 debug 模式重复启动）
    if not app.debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        from app.services.scheduler import init_scheduler
        init_scheduler(app)

    return app
