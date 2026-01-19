from flask import Blueprint, jsonify, request, current_app
from app.models import Server, Video
from app import db, socketio
import requests
import json
from datetime import datetime

p2p_bp = Blueprint('p2p', __name__)

@p2p_bp.route('/register', methods=['POST'])
def register_peer():
    data = request.json
    url = data.get('url')
    name = data.get('name')
    server_id = data.get('server_id')
    
    if not url or not name:
        return jsonify({'error': 'Missing url or name'}), 400
        
    # Check if exists
    peer = Server.query.filter_by(url=url).first()
    if not peer:
        peer = Server(url=url, name=name, server_id_uuid=server_id)
        db.session.add(peer)
        socketio.emit('peer_joined', {'name': name, 'url': url})
    else:
        peer.name = name
        peer.last_seen = datetime.utcnow()
        if server_id:
            peer.server_id_uuid = server_id
            
    db.session.commit()
    
    return jsonify({'message': 'Registered', 'server_id': current_app.config.get('SERVER_ID')})

@p2p_bp.route('/list', methods=['GET'])
def list_peers():
    peers = Server.query.all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'url': p.url,
        'last_seen': p.last_seen.isoformat()
    } for p in peers])

@p2p_bp.route('/sync/request', methods=['POST'])
def sync_request():
    # Simple sync: return all local videos
    videos = Video.query.filter_by(origin_server_id=None).all()
    return jsonify([{
        'filename': v.filename,
        'size': v.size,
        'sha256': v.sha256,
        'path': v.path # In real P2P, don't expose local path, expose a stream URL
    } for v in videos])

# Mesh-specific endpoints
@p2p_bp.route('/mesh/servers', methods=['GET'])
def mesh_list_servers():
    """List all discovered servers in the mesh"""
    servers = Server.query.order_by(Server.last_seen.desc()).all()
    
    result = []
    for server in servers:
        metadata = {}
        if server.metadata_json:
            try:
                metadata = json.loads(server.metadata_json)
            except:
                pass
        
        result.append({
            'id': server.id,
            'server_id': server.server_id_uuid,
            'name': server.name,
            'url': server.url,
            'last_seen': server.last_seen.isoformat(),
            'video_count': metadata.get('video_count', 0),
            'capabilities': metadata.get('capabilities', {}),
            'ip_address': metadata.get('ip_address', 'unknown')
        })
    
    return jsonify(result)

@p2p_bp.route('/mesh/status', methods=['GET'])
def mesh_status():
    """Get current mesh network status"""
    total_servers = Server.query.count()
    local_videos = Video.query.filter_by(origin_server_id=None).count()
    
    return jsonify({
        'mesh_enabled': current_app.config.get('MESH_ENABLED', True),
        'server_id': current_app.config.get('SERVER_ID'),
        'server_name': current_app.config.get('MESH_SERVER_NAME'),
        'total_servers': total_servers,
        'local_videos': local_videos,
        'broadcast_interval': current_app.config.get('MESH_BROADCAST_INTERVAL', 30),
        'timeout': current_app.config.get('MESH_TIMEOUT', 90)
    })

@p2p_bp.route('/mesh/announce', methods=['POST'])
def mesh_announce():
    """Manually trigger a server announcement"""
    from app.services.mesh_discovery import mesh_service
    
    if not mesh_service.running:
        return jsonify({'error': 'Mesh service not running'}), 503
    
    # The service will broadcast on its next cycle
    return jsonify({'message': 'Announcement will be sent on next broadcast cycle'})

@p2p_bp.route('/mesh/server/<int:server_id>', methods=['GET'])
def mesh_server_details(server_id):
    """Get detailed information about a specific server"""
    server = db.get_or_404(Server, server_id)
    
    metadata = {}
    if server.metadata_json:
        try:
            metadata = json.loads(server.metadata_json)
        except:
            pass
    
    return jsonify({
        'id': server.id,
        'server_id': server.server_id_uuid,
        'name': server.name,
        'url': server.url,
        'last_seen': server.last_seen.isoformat(),
        'video_count': metadata.get('video_count', 0),
        'capabilities': metadata.get('capabilities', {}),
        'ip_address': metadata.get('ip_address', 'unknown'),
        'metadata': metadata
    })

