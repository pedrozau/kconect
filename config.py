import os
import socket
import uuid
from pathlib import Path
from pathlib import Path
from settings_helper import choose_directory

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-this'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Dynamic Video Directory
    _default_video_dir = choose_directory('videos')['path']
    VIDEO_DIR = os.environ.get('VIDEO_DIR') or _default_video_dir
    print(f"Configured VIDEO_DIR: {VIDEO_DIR}")
    THUMBNAIL_DIR = os.environ.get('THUMBNAIL_DIR') or os.path.join(BASE_DIR, 'thumbnails')
    
    # Create directories if they don't exist
    os.makedirs(VIDEO_DIR, exist_ok=True)
    os.makedirs(THUMBNAIL_DIR, exist_ok=True)
    
    # Mesh Discovery Configuration
    MESH_ENABLED = os.environ.get('MESH_ENABLED', 'true').lower() == 'true'
    MESH_SERVER_NAME = os.environ.get('MESH_SERVER_NAME') or socket.gethostname()
    MESH_BROADCAST_INTERVAL = int(os.environ.get('MESH_BROADCAST_INTERVAL', 30))
    MESH_TIMEOUT = int(os.environ.get('MESH_TIMEOUT', 90))
    MESH_MULTICAST_GROUP = os.environ.get('MESH_MULTICAST_GROUP', '224.0.0.251')
    MESH_MULTICAST_PORT = int(os.environ.get('MESH_MULTICAST_PORT', 5353))
    
    # Server Identity
    SERVER_ID = os.environ.get('SERVER_ID') or str(uuid.uuid4())
    
    # YouTube API Configuration
    YOUTUBE_API_KEY = os.environ.get('YOUTUBE_API_KEY', 'AIzaSyDx9TLAsOKE1teUJui9OUWxVm2KvwyIZ2Y')
    YOUTUBE_ENABLED = os.environ.get('YOUTUBE_ENABLED', 'true').lower() == 'true' and YOUTUBE_API_KEY != ''
    YOUTUBE_CACHE_DURATION = int(os.environ.get('YOUTUBE_CACHE_DURATION', 3600))
    YOUTUBE_MAX_RESULTS = int(os.environ.get('YOUTUBE_MAX_RESULTS', 50))

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'kconect.db')

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'kconect.db')

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
