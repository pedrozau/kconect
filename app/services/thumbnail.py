import os
import subprocess
from flask import current_app
from app import db
from app.models import Video, Thumbnail

def generate_thumbnail(video_id):
    video = db.session.get(Video, video_id)
    if not video or not os.path.exists(video.path):
        return None

    thumbnail_dir = current_app.config['THUMBNAIL_DIR']
    thumbnail_filename = f"{video.id}_{video.filename}.jpg"
    thumbnail_path = os.path.join(thumbnail_dir, thumbnail_filename)

    # Check if thumbnail already exists
    if os.path.exists(thumbnail_path):
        return thumbnail_path

    # FFmpeg command to extract a frame at 10% or 5 seconds
    timestamp = "00:00:05"
    
    cmd = [
        'ffmpeg',
        '-ss', timestamp,
        '-i', video.path,
        '-vframes', '1',
        '-q:v', '2',
        '-y',
        thumbnail_path
    ]

    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Save to DB
        thumb = Thumbnail(video_id=video.id, path=thumbnail_path)
        db.session.add(thumb)
        db.session.commit()
        
        return thumbnail_path
    except subprocess.CalledProcessError as e:
        print(f"Error generating thumbnail for {video.filename}: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

def generate_all_thumbnails():
    videos = Video.query.filter_by(origin_server_id=None).all()
    print(f"Generating thumbnails for {len(videos)} videos...")
    for video in videos:
        # Check if already has thumbnail
        if not video.thumbnails:
            generate_thumbnail(video.id)
    print("Thumbnail generation complete.")
