import os
import re
from flask import Blueprint, jsonify, request, current_app, Response, send_file, abort
from app.models import Video, Server
from app.services.scanner import scan_videos
from flask import Blueprint, jsonify, request, current_app, Response, send_file, abort
from app.models import Video, Server, Favorite, History, Thumbnail, Settings
from app.services.scanner import scan_videos
from app.services.thumbnail import generate_all_thumbnails
from app import db
import settings_helper as settings
from app.utils.sorting import natural_sort_key
from datetime import datetime, timedelta, timezone
import platform
import qrcode
import io
import socket
from flask import send_file

api_bp = Blueprint('api', __name__)

@api_bp.route('/status')
def status():
    return jsonify({'status': 'ok'})

@api_bp.route('/videos/scan', methods=['POST'])
def trigger_scan():
    scan_videos()
    # In a real app, this should be a background job
    generate_all_thumbnails()
    return jsonify({'message': 'Scan and thumbnail generation completed'})

@api_bp.route('/videos')
def list_videos():
    query = Video.query
    
    # Filters
    folder = request.args.get('folder')
    if folder:
        query = query.filter_by(folder=folder)
        
    search = request.args.get('q')
    if search:
        query = query.filter(Video.filename.ilike(f'%{search}%'))

    videos = query.order_by(Video.added_at.desc()).all()
    
    # If folder filter is active, apply natural sort
    if folder:
        videos.sort(key=lambda v: natural_sort_key(v.filename))
    
    return jsonify([{
        'id': v.id,
        'filename': v.filename,
        'folder': v.folder,
        'size': v.size,
        'format': v.format,
        'duration': v.duration,
        'origin_server_id': v.origin_server_id
    } for v in videos])

@api_bp.route('/folders')
def list_folders():
    """List all unique folders containing videos."""
    # Get distinct folders from Video table
    folders = db.session.query(Video.folder).distinct().all()
    # folders is a list of tuples [('folder1',), ('folder2',)]
    
    # Clean up and sort
    folder_list = sorted([f[0] for f in folders if f[0]])
    
    return jsonify(folder_list)

@api_bp.route('/qrcode')
def get_qrcode():
    """Generate QR Code for the server URL using LAN IP."""
    # Get local IP address
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Doesn't need to be reachable
        s.connect(('10.255.255.255', 1))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = '127.0.0.1'

    # Get port from request or default to 5000
    port = request.host.split(':')[-1] if ':' in request.host else '5000'
    
    url = f"http://{local_ip}:{port}"
    
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf)
    buf.seek(0)
    
    return send_file(buf, mimetype='image/png')

@api_bp.route('/videos/<int:video_id>/next')
def get_next_video(video_id):
    """Get the next video in the same folder."""
    current_video = db.get_or_404(Video, video_id)
    
    # Get all videos in the same folder
    folder_videos = Video.query.filter_by(folder=current_video.folder).all()
    
    # Sort naturally
    folder_videos.sort(key=lambda v: natural_sort_key(v.filename))
    
    # Find current index
    try:
        current_index = next(i for i, v in enumerate(folder_videos) if v.id == video_id)
        
        # Get next video (looping or not)
        if current_index + 1 < len(folder_videos):
            next_video = folder_videos[current_index + 1]
        else:
            # Optional: Loop back to start
            next_video = folder_videos[0]
            
        return jsonify({
            'id': next_video.id,
            'filename': next_video.filename
        })
    except StopIteration:
        return jsonify(None)


@api_bp.route('/videos/<int:video_id>')
def get_video(video_id):
    video = db.get_or_404(Video, video_id)
    return jsonify({
        'id': video.id,
        'filename': video.filename,
        'path': video.path,
        'folder': video.folder,
        'size': video.size,
        'format': video.format,
        'duration': video.duration,
        'origin_server_id': video.origin_server_id
    })

@api_bp.route('/videos/<int:video_id>/stream')
def stream_video(video_id):
    video = db.get_or_404(Video, video_id)
    
    if video.origin_server_id:
        # If remote, we should redirect or proxy (not implemented yet)
        return jsonify({'error': 'Remote streaming not implemented yet'}), 501

    path = video.path
    if not os.path.exists(path):
        abort(404)

    file_size = os.path.getsize(path)
    file_mtime = os.path.getmtime(path)
    range_header = request.headers.get('Range', None)

    # Non-range request - full file
    if not range_header:
        response = send_file(path)
        # Add caching headers for full file requests
        response.headers['Cache-Control'] = 'public, max-age=3600'
        response.headers['Accept-Ranges'] = 'bytes'
        response.headers['Last-Modified'] = datetime.fromtimestamp(file_mtime, timezone.utc).strftime('%a, %d %b %Y %H:%M:%S GMT')
        return response

    # Parse range request
    byte1, byte2 = 0, None
    m = re.search(r'(\d+)-(\d*)', range_header)
    g = m.groups()

    if g[0]: byte1 = int(g[0])
    if g[1]: byte2 = int(g[1])

    # Optimize chunk size for better network resilience
    # Cap chunks at 512KB to handle poor network conditions better
    MAX_CHUNK_SIZE = 512 * 1024  # 512KB
    length = file_size - byte1
    if byte2 is not None:
        length = byte2 + 1 - byte1
    
    # Apply chunk size limit if requested range is too large
    if length > MAX_CHUNK_SIZE:
        length = MAX_CHUNK_SIZE
        byte2 = byte1 + length - 1

    # Read and send chunk
    data = None
    with open(path, 'rb') as f:
        f.seek(byte1)
        data = f.read(length)

    rv = Response(data, 206, mimetype='video/mp4', direct_passthrough=True)
    rv.headers.add('Content-Range', 'bytes {0}-{1}/{2}'.format(byte1, byte1 + length - 1, file_size))
    rv.headers.add('Accept-Ranges', 'bytes')
    rv.headers.add('Cache-Control', 'public, max-age=3600')
    rv.headers.add('Last-Modified', datetime.fromtimestamp(file_mtime, timezone.utc).strftime('%a, %d %b %Y %H:%M:%S GMT'))
    return rv

@api_bp.route('/videos/<int:video_id>/thumbnail')
def get_thumbnail(video_id):
    video = db.get_or_404(Video, video_id)
    
    # If remote, handle differently (TODO)
    
    thumbnail = Thumbnail.query.filter_by(video_id=video_id).first()
    if thumbnail and os.path.exists(thumbnail.path):
        return send_file(thumbnail.path)
    
    # Return a default placeholder if no thumbnail
    # For now, 404
    return jsonify({'error': 'Thumbnail not found'}), 404

# --- Favorites ---

@api_bp.route('/favorites', methods=['GET'])
def list_favorites():
    favorites = Favorite.query.order_by(Favorite.added_at.desc()).all()
    # Join with Video to get details
    results = []
    for fav in favorites:
        video = db.session.get(Video, fav.video_id)
        if video:
            results.append({
                'id': video.id,
                'filename': video.filename,
                'size': video.size,
                'duration': video.duration,
                'origin_server_id': video.origin_server_id,
                'favorite_id': fav.id,
                'added_at': fav.added_at.isoformat()
            })
    return jsonify(results)

@api_bp.route('/favorites', methods=['POST'])
def add_favorite():
    data = request.json
    video_id = data.get('video_id')
    
    if not video_id:
        return jsonify({'error': 'video_id required'}), 400
        
    existing = Favorite.query.filter_by(video_id=video_id).first()
    if existing:
        return jsonify({'message': 'Already in favorites', 'id': existing.id})
        
    fav = Favorite(video_id=video_id)
    db.session.add(fav)
    db.session.commit()
    
    # Trigger P2P sync (TODO)
    
    return jsonify({'message': 'Added to favorites', 'id': fav.id})

@api_bp.route('/favorites/<int:video_id>', methods=['DELETE'])
def remove_favorite(video_id):
    fav = Favorite.query.filter_by(video_id=video_id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        return jsonify({'message': 'Removed from favorites'})
    return jsonify({'error': 'Not found'}), 404

@api_bp.route('/favorites/<int:video_id>', methods=['GET'])
def check_favorite(video_id):
    fav = Favorite.query.filter_by(video_id=video_id).first()
    return jsonify({'is_favorite': bool(fav)})

@api_bp.route('/favorites/<int:video_id>', methods=['POST'])
def toggle_favorite(video_id):
    """Toggle favorite status for a video."""
    fav = Favorite.query.filter_by(video_id=video_id).first()
    
    if fav:
        # Remove from favorites
        db.session.delete(fav)
        db.session.commit()
        return jsonify({'message': 'Removed from favorites', 'is_favorite': False})
    else:
        # Add to favorites
        fav = Favorite(video_id=video_id)
        db.session.add(fav)
        db.session.commit()
        return jsonify({'message': 'Added to favorites', 'is_favorite': True})

# --- History ---

@api_bp.route('/history/<int:video_id>', methods=['GET', 'POST'])
def handle_history(video_id):
    if request.method == 'POST':
        data = request.json
        position = data.get('position') # seconds
        
        if position is None:
            return jsonify({'error': 'Invalid data'}), 400
            
        hist = History.query.filter_by(video_id=video_id).first()
        if not hist:
            hist = History(video_id=video_id)
            db.session.add(hist)
        
        hist.position_seconds = position
        hist.played_at = datetime.now(timezone.utc)
        db.session.commit()
        
        return jsonify({'message': 'History updated'})
    else:
        # GET
        hist = History.query.filter_by(video_id=video_id).first()
        if hist:
            return jsonify({'position': hist.position_seconds})
        return jsonify({'position': 0})

# --- Settings & System ---

@api_bp.route('/settings', methods=['GET'])
def get_settings():
    video_dir = Settings.get_value('VIDEO_DIR', current_app.config.get('VIDEO_DIR'))
    return jsonify({
        'video_dir': video_dir
    })

@api_bp.route('/settings', methods=['POST'])
def update_settings():
    data = request.json
    video_dir = data.get('video_dir')
    
    if video_dir:
        if not os.path.exists(video_dir):
             return jsonify({'error': 'Directory does not exist'}), 400
        
        try:
            Settings.set_value('VIDEO_DIR', video_dir)
        except Exception as e:
            current_app.logger.error(f"Error updating settings: {e}")
            return jsonify({'error': str(e)}), 500
        
    return jsonify({'message': 'Settings updated'})

@api_bp.route('/system/directories', methods=['GET'])
def get_system_directories():
    """Get dynamic system directories."""
    return jsonify(settings.get_directories())


@api_bp.route('/system/browse', methods=['GET'])
def browse_filesystem():
    path = request.args.get('path')
    system = platform.system()
    
    # Handle "Root" request
    if not path or path == 'ROOT':
        if system == 'Windows':
            # List available drives
            drives = []
            import string
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.exists(drive):
                    drives.append({
                        'name': drive,
                        'path': drive,
                        'type': 'drive'
                    })
            return jsonify({
                'current_path': '',
                'items': drives
            })
        else:
            # Linux/Unix root
            path = '/'

    # Normalize path
    path = os.path.normpath(path)
    
    if not os.path.exists(path) or not os.path.isdir(path):
         return jsonify({'error': 'Invalid path'}), 400

    try:
        items = []
        # Add parent directory logic
        parent = os.path.dirname(path)
        
        # Handle navigating "up" from root
        if parent == path:
            # We are at root
            if system == 'Windows':
                # Go back to drive list
                items.append({'name': '.. (Drives)', 'path': 'ROOT', 'type': 'dir'})
            # On Linux, / is root, no parent
        else:
            items.append({'name': '..', 'path': parent, 'type': 'dir'})
            
        with os.scandir(path) as it:
            for entry in it:
                if entry.is_dir() and not entry.name.startswith('.'):
                    items.append({
                        'name': entry.name,
                        'path': entry.path,
                        'type': 'dir'
                    })
        
        # Sort by name
        items.sort(key=lambda x: x['name'])
        
        return jsonify({
            'current_path': path,
            'items': items
        })
    except PermissionError:
        return jsonify({'error': 'Permission denied'}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500
