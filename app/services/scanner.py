import os
import hashlib
from datetime import datetime
from flask import current_app
from app import db
from app.models import Video, Settings

VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.avi', '.mov', '.webm'}

def calculate_sha256(filepath, chunk_size=8192):
    """Calculate SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        # Read first chunk
        chunk = f.read(chunk_size)
        sha256_hash.update(chunk)
        # Seek to middle
        f.seek(os.path.getsize(filepath) // 2)
        chunk = f.read(chunk_size)
        sha256_hash.update(chunk)
        # Seek to end - chunk_size
        f.seek(max(0, os.path.getsize(filepath) - chunk_size))
        chunk = f.read(chunk_size)
        sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def scan_videos():
    """Scan configured directory for video files and update DB."""
    default_dir = current_app.config['VIDEO_DIR']
    video_dir = Settings.get_value('VIDEO_DIR', default_dir)
    
    found_paths = set()
    
    print(f"Scanning {video_dir} for videos...")

    if not os.path.exists(video_dir):
        print(f"Directory {video_dir} does not exist.")
        return

    for root, dirs, files in os.walk(video_dir):
        for file in files:
            if os.path.splitext(file)[1].lower() in VIDEO_EXTENSIONS:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, video_dir)
                found_paths.add(full_path)
                
                # Check if video already exists
                video = Video.query.filter_by(path=full_path).first()
                
                if not video:
                    try:
                        size = os.path.getsize(full_path)
                        # For now, we skip duration extraction to keep it simple, 
                        # or we can add it later with ffmpeg probe
                        
                        video = Video(
                            path=full_path,
                            filename=file,
                            size=size,
                            format=os.path.splitext(file)[1].lower()[1:],
                            folder=os.path.dirname(rel_path),
                            sha256=calculate_sha256(full_path) # Simple partial hash for speed
                        )
                        db.session.add(video)
                        print(f"Added new video: {file}")
                    except Exception as e:
                        print(f"Error processing {file}: {e}")

    # Remove missing videos
    # This is a simple approach; for P2P we might want to mark as 'missing' instead
    all_videos = Video.query.filter_by(origin_server_id=None).all()
    for video in all_videos:
        if video.path not in found_paths:
            print(f"Removing missing video: {video.filename}")
            db.session.delete(video)

    db.session.commit()
    print("Scan complete.")
