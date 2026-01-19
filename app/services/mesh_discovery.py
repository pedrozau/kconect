import socket
import json
import threading
import time
import logging
from datetime import datetime, timedelta, timezone
from flask import current_app
from app import db, socketio
from app.models import Server, Video

logger = logging.getLogger(__name__)

class MeshDiscoveryService:
    """
    Service for automatic discovery of kconect servers on the local network.
    Uses UDP multicast for broadcasting and listening to server announcements.
    """
    
    def __init__(self, app=None):
        self.app = app
        self.running = False
        self.broadcast_thread = None
        self.listen_thread = None
        self.cleanup_thread = None
        self.sock = None
        
    def init_app(self, app):
        """Initialize the service with Flask app context"""
        self.app = app
        
    def start(self):
        """Start the mesh discovery service"""
        if not self.app:
            logger.error("App not initialized")
            return
            
        if not self.app.config.get('MESH_ENABLED', True):
            logger.info("Mesh discovery is disabled")
            return
            
        self.running = True
        
        # Start broadcast thread
        self.broadcast_thread = threading.Thread(target=self._broadcast_loop, daemon=True)
        self.broadcast_thread.start()
        
        # Start listen thread
        self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listen_thread.start()
        
        # Start cleanup thread
        self.cleanup_thread = threading.Thread(target=self._cleanup_loop, daemon=True)
        self.cleanup_thread.start()
        
        logger.info("Mesh discovery service started")
        
    def stop(self):
        """Stop the mesh discovery service"""
        self.running = False
        if self.sock:
            self.sock.close()
        logger.info("Mesh discovery service stopped")
        
    def _get_server_info(self):
        """Get current server information to broadcast"""
        with self.app.app_context():
            video_count = Video.query.filter_by(origin_server_id=None).count()
            
            # Get server URL
            port = self.app.config.get('SERVER_PORT', 5000)
            host = self._get_local_ip()
            url = f"http://{host}:{port}"
            
            return {
                'server_id': self.app.config.get('SERVER_ID'),
                'name': self.app.config.get('MESH_SERVER_NAME', socket.gethostname()),
                'url': url,
                'video_count': video_count,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'capabilities': {
                    'streaming': True,
                    'p2p': True,
                    'version': '1.0.0'
                }
            }
    
    def _get_local_ip(self):
        """Get the local IP address of this machine"""
        try:
            # Create a socket to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            return "127.0.0.1"
    
    def _broadcast_loop(self):
        """Continuously broadcast server information"""
        multicast_group = self.app.config.get('MESH_MULTICAST_GROUP', '224.0.0.251')
        multicast_port = self.app.config.get('MESH_MULTICAST_PORT', 5353)
        interval = self.app.config.get('MESH_BROADCAST_INTERVAL', 30)
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        
        logger.info(f"Broadcasting to {multicast_group}:{multicast_port} every {interval}s")
        
        while self.running:
            try:
                server_info = self._get_server_info()
                message = json.dumps(server_info).encode('utf-8')
                sock.sendto(message, (multicast_group, multicast_port))
                logger.debug(f"Broadcast sent: {server_info['name']}")
            except Exception as e:
                logger.error(f"Broadcast error: {e}")
            
            time.sleep(interval)
        
        sock.close()
    
    def _listen_loop(self):
        """Listen for broadcasts from other servers"""
        multicast_group = self.app.config.get('MESH_MULTICAST_GROUP', '224.0.0.251')
        multicast_port = self.app.config.get('MESH_MULTICAST_PORT', 5353)
        
        # Create socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        # Bind to the port
        sock.bind(('', multicast_port))
        
        # Join multicast group
        mreq = socket.inet_aton(multicast_group) + socket.inet_aton('0.0.0.0')
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        
        # Set timeout for graceful shutdown
        sock.settimeout(1.0)
        self.sock = sock
        
        logger.info(f"Listening on {multicast_group}:{multicast_port}")
        
        while self.running:
            try:
                data, address = sock.recvfrom(4096)
                self._handle_announcement(data, address)
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    logger.error(f"Listen error: {e}")
        
        sock.close()
    
    def _handle_announcement(self, data, address):
        """Handle received server announcement"""
        try:
            # Try to decode as UTF-8
            try:
                message = data.decode('utf-8')
            except UnicodeDecodeError:
                # Not UTF-8, ignore (likely other multicast traffic)
                return
            
            # Try to parse as JSON
            try:
                server_info = json.loads(message)
            except json.JSONDecodeError:
                # Not JSON, ignore (likely other multicast traffic)
                return
            
            # Validate it's a kconect announcement
            if not all(key in server_info for key in ['server_id', 'name', 'url']):
                # Missing required fields, not a kconect announcement
                return
            
            # Ignore our own broadcasts
            if server_info.get('server_id') == self.app.config.get('SERVER_ID'):
                return
            
            logger.debug(f"Received announcement from {server_info.get('name')} at {address}")
            
            with self.app.app_context():
                # Find or create server
                server = Server.query.filter_by(server_id_uuid=server_info['server_id']).first()
                
                is_new = False
                if not server:
                    server = Server(
                        server_id_uuid=server_info['server_id'],
                        url=server_info['url'],
                        name=server_info['name']
                    )
                    db.session.add(server)
                    is_new = True
                else:
                    # Update existing server
                    server.url = server_info['url']
                    server.name = server_info['name']
                    server.last_seen = datetime.now(timezone.utc)
                
                # Update metadata
                server.metadata_json = json.dumps({
                    'video_count': server_info.get('video_count', 0),
                    'capabilities': server_info.get('capabilities', {}),
                    'ip_address': address[0]
                })
                
                db.session.commit()
                
                # Emit WebSocket event
                event_type = 'server_discovered' if is_new else 'server_updated'
                socketio.emit(event_type, {
                    'id': server.id,
                    'name': server.name,
                    'url': server.url,
                    'video_count': server_info.get('video_count', 0),
                    'last_seen': server.last_seen.isoformat()
                })
                
                if is_new:
                    logger.info(f"New server discovered: {server.name} ({server.url})")
                
        except Exception as e:
            # Log unexpected errors but don't crash
            logger.debug(f"Error handling announcement: {e}")
    
    def _cleanup_loop(self):
        """Remove servers that haven't been seen recently"""
        timeout = self.app.config.get('MESH_TIMEOUT', 90)
        
        while self.running:
            try:
                with self.app.app_context():
                    cutoff_time = datetime.now(timezone.utc) - timedelta(seconds=timeout)
                    dead_servers = Server.query.filter(Server.last_seen < cutoff_time).all()
                    
                    for server in dead_servers:
                        logger.info(f"Removing inactive server: {server.name}")
                        
                        # Emit WebSocket event
                        socketio.emit('server_removed', {
                            'id': server.id,
                            'name': server.name
                        })
                        
                        db.session.delete(server)
                    
                    if dead_servers:
                        db.session.commit()
                        
            except Exception as e:
                logger.error(f"Cleanup error: {e}")
            
            time.sleep(30)  # Check every 30 seconds

# Global instance
mesh_service = MeshDiscoveryService()
