from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_socketio import SocketIO
from flask_cors import CORS
from config import config
import atexit

db = SQLAlchemy()
migrate = Migrate()
socketio = SocketIO()

def create_app(config_name='default'):
    flask_app = Flask(__name__)
    flask_app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    socketio.init_app(flask_app, cors_allowed_origins="*")
    CORS(flask_app)

    # Register blueprints
    from .routes.main import main_bp
    from .routes.api import api_bp
    from .routes.p2p import p2p_bp
    from .routes.youtube_routes import youtube_bp

    flask_app.register_blueprint(main_bp)
    flask_app.register_blueprint(api_bp, url_prefix='/api')
    flask_app.register_blueprint(p2p_bp, url_prefix='/api/p2p')
    flask_app.register_blueprint(youtube_bp)  # Already has /api/youtube prefix

    # Import socketio events
    with flask_app.app_context():
        import app.services.sync
        
        # Initialize and start mesh discovery service
        db.create_all()
        from app.services.mesh_discovery import mesh_service
        mesh_service.init_app(flask_app)
        mesh_service.start()
        
        # Register cleanup on shutdown
        atexit.register(lambda: mesh_service.stop())

    return flask_app

