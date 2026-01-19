from gevent import monkey
monkey.patch_all()

import os
from app import create_app, db
from app.models import Server, Video, Thumbnail, Favorite, History, SyncLog
from flask_migrate import Migrate

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

@app.shell_context_processor
def make_shell_context():
    return dict(db=db, Server=Server, Video=Video, Thumbnail=Thumbnail, Favorite=Favorite, History=History, SyncLog=SyncLog)

@app.cli.command()
def scan_videos():
    """Scan video directory for new files."""
    from app.services.scanner import scan_videos
    scan_videos()

@app.cli.command()
def generate_thumbnails():
    """Generate thumbnails for all videos."""
    from app.services.thumbnail import generate_all_thumbnails
    generate_all_thumbnails()


if __name__ == '__main__':
    from flask_socketio import SocketIO
    # We need to import socketio from app to run it
    from app import socketio
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
