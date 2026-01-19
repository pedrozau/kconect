"""
YouTube API Routes
Handles all YouTube-related endpoints
"""

from flask import Blueprint, jsonify, request, current_app
from app.services.youtube_service import YouTubeService
from app.models import (
    YouTubeChannel, YouTubeVideo, YouTubeFavorite, 
    YouTubeHistory, db
)
from datetime import datetime, timezone
import json

youtube_bp = Blueprint('youtube', __name__, url_prefix='/api/youtube')


def get_youtube_service():
    """Helper to get YouTube service instance"""
    return YouTubeService()


@youtube_bp.route('/status', methods=['GET'])
def youtube_status():
    """Check if YouTube integration is enabled"""
    yt_service = get_youtube_service()
    return jsonify({
        'enabled': yt_service.is_enabled(),
        'has_api_key': bool(current_app.config.get('YOUTUBE_API_KEY'))
    })


@youtube_bp.route('/channels', methods=['GET'])
def list_channels():
    """
    List curated YouTube channels
    Query params: category, language
    """
    category = request.args.get('category')  # 'programming' or 'cybersecurity'
    language = request.args.get('language')  # 'pt' or 'en'
    
    yt_service = get_youtube_service()
    
    if not yt_service.is_enabled():
        return jsonify({'error': 'YouTube integration not enabled'}), 503
    
    # Get curated channels
    curated_channels = yt_service.get_curated_channels(category=category, language=language)
    
    # Check if channels are in database and fetch details
    channels_data = []
    for channel_info in curated_channels:
        channel_id = channel_info['channel_id']
        
        # Check if channel exists in database
        channel = YouTubeChannel.query.filter_by(channel_id=channel_id).first()
        
        # If not in DB or cache is old, fetch from API
        if not channel or (datetime.now(timezone.utc) - channel.cached_at).seconds > current_app.config.get('YOUTUBE_CACHE_DURATION', 3600):
            details = yt_service.get_channel_details(channel_id)
            
            if details:
                if not channel:
                    channel = YouTubeChannel(channel_id=channel_id)
                    db.session.add(channel)
                
                # Update channel data
                channel.title = details['title']
                channel.description = details['description']
                channel.thumbnail_url = details['thumbnail_url']
                channel.subscriber_count = details['subscriber_count']
                channel.video_count = details['video_count']
                channel.view_count = details['view_count']
                channel.category = channel_info['category']
                channel.language = channel_info['language']
                channel.is_featured = True
                channel.published_at = details['published_at']
                channel.cached_at = datetime.now(timezone.utc)
                
                try:
                    db.session.commit()
                except Exception as e:
                    db.session.rollback()
                    current_app.logger.error(f"Error saving channel: {e}")
        
        if channel:
            channels_data.append({
                'id': channel.id,
                'channel_id': channel.channel_id,
                'title': channel.title,
                'description': channel.description,
                'thumbnail_url': channel.thumbnail_url,
                'subscriber_count': channel.subscriber_count,
                'video_count': channel.video_count,
                'view_count': channel.view_count,
                'category': channel.category,
                'language': channel.language,
                'is_featured': channel.is_featured
            })
    
    return jsonify({'channels': channels_data})


@youtube_bp.route('/channels/<channel_id>/videos', methods=['GET'])
def get_channel_videos(channel_id):
    """
    Get videos from a specific channel
    Query params: max_results, page_token
    """
    max_results = request.args.get('max_results', 20, type=int)
    page_token = request.args.get('page_token')
    
    yt_service = get_youtube_service()
    
    if not yt_service.is_enabled():
        return jsonify({'error': 'YouTube integration not enabled'}), 503
    
    # Fetch videos from API
    result = yt_service.get_channel_videos(channel_id, max_results=max_results, page_token=page_token)
    
    # Save videos to database
    videos_data = []
    for video_info in result['videos']:
        youtube_id = video_info['youtube_id']
        
        # Check if video exists in database
        video = YouTubeVideo.query.filter_by(youtube_id=youtube_id).first()
        
        if not video:
            video = YouTubeVideo(youtube_id=youtube_id)
            db.session.add(video)
        
        # Update video data
        video.title = video_info['title']
        video.description = video_info['description']
        video.thumbnail_url = video_info['thumbnail_url']
        video.duration = video_info['duration']
        video.view_count = video_info['view_count']
        video.like_count = video_info.get('like_count', 0)
        video.published_at = video_info['published_at']
        video.channel_title = video_info['channel_title']
        video.tags = json.dumps(video_info.get('tags', []))
        video.cached_at = datetime.now(timezone.utc)
        
        # Link to channel if exists
        channel = YouTubeChannel.query.filter_by(channel_id=video_info['channel_id']).first()
        if channel:
            video.channel_id = channel.id
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error saving video: {e}")
        
        videos_data.append({
            'id': video.id,
            'youtube_id': video.youtube_id,
            'title': video.title,
            'description': video.description,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'duration_formatted': YouTubeService.format_duration(video.duration),
            'view_count': video.view_count,
            'view_count_formatted': YouTubeService.format_view_count(video.view_count),
            'like_count': video.like_count,
            'published_at': video.published_at,
            'channel_title': video.channel_title,
            'tags': json.loads(video.tags) if video.tags else []
        })
    
    return jsonify({
        'videos': videos_data,
        'next_page_token': result.get('next_page_token')
    })


@youtube_bp.route('/search', methods=['GET'])
def search_videos():
    """
    Search YouTube videos
    Query params: q (query), category, max_results, page_token
    """
    query = request.args.get('q', '')
    category = request.args.get('category')
    max_results = request.args.get('max_results', 20, type=int)
    page_token = request.args.get('page_token')
    
    if not query:
        return jsonify({'error': 'Query parameter required'}), 400
    
    yt_service = get_youtube_service()
    
    if not yt_service.is_enabled():
        return jsonify({'error': 'YouTube integration not enabled'}), 503
    
    # Search videos
    result = yt_service.search_videos(query, max_results=max_results, page_token=page_token, category=category)
    
    # Save videos to database (similar to get_channel_videos)
    videos_data = []
    for video_info in result['videos']:
        youtube_id = video_info['youtube_id']
        
        video = YouTubeVideo.query.filter_by(youtube_id=youtube_id).first()
        
        if not video:
            video = YouTubeVideo(youtube_id=youtube_id)
            db.session.add(video)
        
        video.title = video_info['title']
        video.description = video_info['description']
        video.thumbnail_url = video_info['thumbnail_url']
        video.duration = video_info['duration']
        video.view_count = video_info['view_count']
        video.like_count = video_info.get('like_count', 0)
        video.published_at = video_info['published_at']
        video.channel_title = video_info['channel_title']
        video.tags = json.dumps(video_info.get('tags', []))
        video.cached_at = datetime.now(timezone.utc)
        
        channel = YouTubeChannel.query.filter_by(channel_id=video_info['channel_id']).first()
        if channel:
            video.channel_id = channel.id
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error saving video: {e}")
        
        videos_data.append({
            'id': video.id,
            'youtube_id': video.youtube_id,
            'title': video.title,
            'description': video.description,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'duration_formatted': YouTubeService.format_duration(video.duration),
            'view_count': video.view_count,
            'view_count_formatted': YouTubeService.format_view_count(video.view_count),
            'like_count': video.like_count,
            'published_at': video.published_at,
            'channel_title': video.channel_title,
            'tags': json.loads(video.tags) if video.tags else []
        })
    
    return jsonify({
        'videos': videos_data,
        'next_page_token': result.get('next_page_token')
    })


@youtube_bp.route('/video/<youtube_id>', methods=['GET'])
def get_video_details(youtube_id):
    """Get detailed information about a specific video"""
    yt_service = get_youtube_service()
    
    if not yt_service.is_enabled():
        return jsonify({'error': 'YouTube integration not enabled'}), 503
    
    # Check if video exists in database
    video = YouTubeVideo.query.filter_by(youtube_id=youtube_id).first()
    
    # If not in DB or cache is old, fetch from API
    if not video or (datetime.now(timezone.utc) - video.cached_at).seconds > current_app.config.get('YOUTUBE_CACHE_DURATION', 3600):
        videos = yt_service.get_video_details(youtube_id)
        
        if not videos:
            return jsonify({'error': 'Video not found'}), 404
        
        video_info = videos[0]
        
        if not video:
            video = YouTubeVideo(youtube_id=youtube_id)
            db.session.add(video)
        
        video.title = video_info['title']
        video.description = video_info['description']
        video.thumbnail_url = video_info['thumbnail_url']
        video.duration = video_info['duration']
        video.view_count = video_info['view_count']
        video.like_count = video_info.get('like_count', 0)
        video.published_at = video_info['published_at']
        video.channel_title = video_info['channel_title']
        video.tags = json.dumps(video_info.get('tags', []))
        video.cached_at = datetime.now(timezone.utc)
        
        channel = YouTubeChannel.query.filter_by(channel_id=video_info['channel_id']).first()
        if channel:
            video.channel_id = channel.id
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error saving video: {e}")
    
    # Check if favorited
    is_favorited = YouTubeFavorite.query.filter_by(youtube_video_id=video.id).first() is not None
    
    # Get watch history
    history = YouTubeHistory.query.filter_by(youtube_video_id=video.id).order_by(YouTubeHistory.watched_at.desc()).first()
    
    return jsonify({
        'id': video.id,
        'youtube_id': video.youtube_id,
        'title': video.title,
        'description': video.description,
        'thumbnail_url': video.thumbnail_url,
        'duration': video.duration,
        'duration_formatted': YouTubeService.format_duration(video.duration),
        'view_count': video.view_count,
        'view_count_formatted': YouTubeService.format_view_count(video.view_count),
        'like_count': video.like_count,
        'published_at': video.published_at,
        'channel_title': video.channel_title,
        'tags': json.loads(video.tags) if video.tags else [],
        'is_favorited': is_favorited,
        'last_position': history.position_seconds if history else 0
    })


@youtube_bp.route('/trending', methods=['GET'])
def get_trending():
    """
    Get trending videos
    Query params: category, language, max_results
    """
    category = request.args.get('category')
    language = request.args.get('language', 'en')
    max_results = request.args.get('max_results', 20, type=int)
    
    yt_service = get_youtube_service()
    
    if not yt_service.is_enabled():
        return jsonify({'error': 'YouTube integration not enabled'}), 503
    
    videos = yt_service.get_trending_videos(category=category, language=language, max_results=max_results)
    
    # Save videos to database
    videos_data = []
    for video_info in videos:
        youtube_id = video_info['youtube_id']
        
        video = YouTubeVideo.query.filter_by(youtube_id=youtube_id).first()
        
        if not video:
            video = YouTubeVideo(youtube_id=youtube_id)
            db.session.add(video)
        
        video.title = video_info['title']
        video.description = video_info['description']
        video.thumbnail_url = video_info['thumbnail_url']
        video.duration = video_info['duration']
        video.view_count = video_info['view_count']
        video.like_count = video_info.get('like_count', 0)
        video.published_at = video_info['published_at']
        video.channel_title = video_info['channel_title']
        video.tags = json.dumps(video_info.get('tags', []))
        video.cached_at = datetime.now(timezone.utc)
        
        channel = YouTubeChannel.query.filter_by(channel_id=video_info['channel_id']).first()
        if channel:
            video.channel_id = channel.id
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error saving video: {e}")
        
        videos_data.append({
            'id': video.id,
            'youtube_id': video.youtube_id,
            'title': video.title,
            'description': video.description,
            'thumbnail_url': video.thumbnail_url,
            'duration': video.duration,
            'duration_formatted': YouTubeService.format_duration(video.duration),
            'view_count': video.view_count,
            'view_count_formatted': YouTubeService.format_view_count(video.view_count),
            'like_count': video.like_count,
            'published_at': video.published_at,
            'channel_title': video.channel_title,
            'tags': json.loads(video.tags) if video.tags else []
        })
    
    return jsonify({'videos': videos_data})


@youtube_bp.route('/favorites', methods=['GET', 'POST'])
def handle_favorites():
    """Get all favorites or add a new favorite"""
    if request.method == 'GET':
        favorites = YouTubeFavorite.query.order_by(YouTubeFavorite.added_at.desc()).all()
        
        favorites_data = []
        for fav in favorites:
            video = fav.video
            favorites_data.append({
                'id': fav.id,
                'video': {
                    'id': video.id,
                    'youtube_id': video.youtube_id,
                    'title': video.title,
                    'thumbnail_url': video.thumbnail_url,
                    'duration': video.duration,
                    'duration_formatted': YouTubeService.format_duration(video.duration),
                    'view_count': video.view_count,
                    'channel_title': video.channel_title
                },
                'added_at': fav.added_at.isoformat()
            })
        
        return jsonify({'favorites': favorites_data})
    
    elif request.method == 'POST':
        data = request.get_json()
        youtube_id = data.get('youtube_id')
        
        if not youtube_id:
            return jsonify({'error': 'youtube_id required'}), 400
        
        # Get or create video
        video = YouTubeVideo.query.filter_by(youtube_id=youtube_id).first()
        
        if not video:
            return jsonify({'error': 'Video not found'}), 404
        
        # Check if already favorited
        existing = YouTubeFavorite.query.filter_by(youtube_video_id=video.id).first()
        if existing:
            return jsonify({'message': 'Already favorited', 'id': existing.id})
        
        # Add to favorites
        favorite = YouTubeFavorite(youtube_video_id=video.id)
        db.session.add(favorite)
        
        try:
            db.session.commit()
            return jsonify({'message': 'Added to favorites', 'id': favorite.id}), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500


@youtube_bp.route('/favorites/<int:favorite_id>', methods=['DELETE'])
def remove_favorite(favorite_id):
    """Remove a favorite"""
    favorite = YouTubeFavorite.query.get(favorite_id)
    
    if not favorite:
        return jsonify({'error': 'Favorite not found'}), 404
    
    db.session.delete(favorite)
    
    try:
        db.session.commit()
        return jsonify({'message': 'Removed from favorites'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@youtube_bp.route('/history/<youtube_id>', methods=['POST'])
def save_history(youtube_id):
    """Save or update watch history for a video"""
    data = request.get_json()
    position_seconds = data.get('position_seconds', 0)
    client_id = data.get('client_id', 'default')
    
    # Get or create video
    video = YouTubeVideo.query.filter_by(youtube_id=youtube_id).first()
    
    if not video:
        return jsonify({'error': 'Video not found'}), 404
    
    # Check if history entry exists
    history = YouTubeHistory.query.filter_by(
        youtube_video_id=video.id,
        client_id=client_id
    ).first()
    
    if not history:
        history = YouTubeHistory(
            youtube_video_id=video.id,
            client_id=client_id
        )
        db.session.add(history)
    
    history.position_seconds = position_seconds
    history.watched_at = datetime.now(timezone.utc)
    
    try:
        db.session.commit()
        return jsonify({'message': 'History saved', 'position': position_seconds})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@youtube_bp.route('/history', methods=['GET'])
def get_history():
    """Get watch history"""
    limit = request.args.get('limit', 50, type=int)
    
    history_entries = YouTubeHistory.query.order_by(
        YouTubeHistory.watched_at.desc()
    ).limit(limit).all()
    
    history_data = []
    for entry in history_entries:
        video = entry.video
        history_data.append({
            'id': entry.id,
            'video': {
                'id': video.id,
                'youtube_id': video.youtube_id,
                'title': video.title,
                'thumbnail_url': video.thumbnail_url,
                'duration': video.duration,
                'duration_formatted': YouTubeService.format_duration(video.duration),
                'channel_title': video.channel_title
            },
            'position_seconds': entry.position_seconds,
            'watched_at': entry.watched_at.isoformat()
        })
    
    return jsonify({'history': history_data})
