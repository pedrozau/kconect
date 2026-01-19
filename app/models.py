from datetime import datetime, timezone
import uuid
from . import db

class Server(db.Model):
    __tablename__ = 'servers'
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    last_seen = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    server_id_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))
    metadata_json = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<Server {self.name}>'

class Video(db.Model):
    __tablename__ = 'videos'
    id = db.Column(db.Integer, primary_key=True)
    path = db.Column(db.String(512), unique=True, nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    size = db.Column(db.BigInteger, nullable=False)
    duration = db.Column(db.Float, nullable=True)
    format = db.Column(db.String(10), nullable=True)
    folder = db.Column(db.String(255), nullable=True)
    sha256 = db.Column(db.String(64), nullable=True)
    origin_server_id = db.Column(db.String(36), nullable=True) # None means local
    added_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    thumbnails = db.relationship('Thumbnail', backref='video', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Video {self.filename}>'

class Thumbnail(db.Model):
    __tablename__ = 'thumbnails'
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=False)
    path = db.Column(db.String(512), nullable=False)
    generated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class Favorite(db.Model):
    __tablename__ = 'favorites'
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=False)
    origin_server_id = db.Column(db.String(36), nullable=True)
    added_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    client_tag = db.Column(db.String(100), nullable=True) # To identify who favorited it if multi-user

class History(db.Model):
    __tablename__ = 'history'
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=False)
    client_id = db.Column(db.String(100), nullable=True)
    position_seconds = db.Column(db.Float, default=0.0)
    played_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class SyncLog(db.Model):
    __tablename__ = 'sync_logs'
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(50), nullable=False)
    payload_json = db.Column(db.Text, nullable=True)
    ts = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(20), default='pending')

class Settings(db.Model):
    __tablename__ = 'settings'
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)

    @staticmethod
    def get_value(key, default=None):
        setting = Settings.query.filter_by(key=key).first()
        return setting.value if setting else default

    @staticmethod
    def set_value(key, value):
        import time
        from sqlalchemy.exc import OperationalError
        
        max_retries = 5
        retry_delay = 0.1
        
        for attempt in range(max_retries):
            try:
                setting = Settings.query.filter_by(key=key).first()
                if not setting:
                    setting = Settings(key=key)
                    db.session.add(setting)
                setting.value = value
                db.session.commit()
                return
            except OperationalError as e:
                if 'database is locked' in str(e) and attempt < max_retries - 1:
                    db.session.rollback()
                    time.sleep(retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
                raise e

# YouTube Models

class YouTubeChannel(db.Model):
    """Model for YouTube channels"""
    __tablename__ = 'youtube_channels'
    
    id = db.Column(db.Integer, primary_key=True)
    channel_id = db.Column(db.String(50), unique=True, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    thumbnail_url = db.Column(db.String(512), nullable=True)
    subscriber_count = db.Column(db.Integer, default=0)
    video_count = db.Column(db.Integer, default=0)
    view_count = db.Column(db.BigInteger, default=0)
    category = db.Column(db.String(50), nullable=True)  # 'programming' or 'cybersecurity'
    language = db.Column(db.String(10), nullable=True)  # 'pt' or 'en'
    is_featured = db.Column(db.Boolean, default=False)  # Curated channel
    published_at = db.Column(db.String(50), nullable=True)
    cached_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationship
    videos = db.relationship('YouTubeVideo', backref='channel', lazy=True, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<YouTubeChannel {self.title}>'


class YouTubeVideo(db.Model):
    """Model for YouTube videos"""
    __tablename__ = 'youtube_videos'
    
    id = db.Column(db.Integer, primary_key=True)
    youtube_id = db.Column(db.String(50), unique=True, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    thumbnail_url = db.Column(db.String(512), nullable=True)
    duration = db.Column(db.Integer, nullable=True)  # Duration in seconds
    view_count = db.Column(db.BigInteger, default=0)
    like_count = db.Column(db.Integer, default=0)
    published_at = db.Column(db.String(50), nullable=True)
    channel_id = db.Column(db.Integer, db.ForeignKey('youtube_channels.id'), nullable=True)
    channel_title = db.Column(db.String(255), nullable=True)
    tags = db.Column(db.Text, nullable=True)  # JSON string of tags
    cached_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<YouTubeVideo {self.title}>'


class YouTubeFavorite(db.Model):
    """Model for YouTube favorites"""
    __tablename__ = 'youtube_favorites'
    
    id = db.Column(db.Integer, primary_key=True)
    youtube_video_id = db.Column(db.Integer, db.ForeignKey('youtube_videos.id'), nullable=False)
    client_tag = db.Column(db.String(100), nullable=True)
    added_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationship
    video = db.relationship('YouTubeVideo', backref='favorites', lazy=True)
    
    def __repr__(self):
        return f'<YouTubeFavorite {self.youtube_video_id}>'


class YouTubeHistory(db.Model):
    """Model for YouTube watch history"""
    __tablename__ = 'youtube_history'
    
    id = db.Column(db.Integer, primary_key=True)
    youtube_video_id = db.Column(db.Integer, db.ForeignKey('youtube_videos.id'), nullable=False)
    client_id = db.Column(db.String(100), nullable=True)
    position_seconds = db.Column(db.Float, default=0.0)
    watched_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationship
    video = db.relationship('YouTubeVideo', backref='history', lazy=True)
    
    def __repr__(self):
        return f'<YouTubeHistory {self.youtube_video_id}>'
