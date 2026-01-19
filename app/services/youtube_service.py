"""
YouTube Service Module
Handles all interactions with YouTube Data API v3
"""

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta, timezone
from flask import current_app
import isodate
import re


class YouTubeService:
    """Service class for YouTube API operations"""
    
    # Curated channels for programming and cybersecurity
    CURATED_CHANNELS = {
        'programming': {
            'pt': [
                {'channel_id': 'UCWrqsnPLl6aRX0ECUmPaZEw', 'name': 'Código Fonte TV'},
                {'channel_id': 'UCU5JicSrEM5A63jkJ2QvGYw', 'name': 'Filipe Deschamps'},
                {'channel_id': 'UC5cf7JWAJg8a6O9YadN1VSw', 'name': 'Programador BR'},
                {'channel_id': 'UCdo-W7FrbMnMKPkJNsSzPdA', 'name': 'Fabio Akita'},
                {'channel_id': 'UCEf5U1dB5a2e2S-XUlnhxSA', 'name': 'Attekita Dev'},
            ],
            'en': [
                {'channel_id': 'UCsBjURrPoezykLs9EqgamOA', 'name': 'Fireship'},
                {'channel_id': 'UC29ju8bIPH5as8OGnQzwJyA', 'name': 'Traversy Media'},
                {'channel_id': 'UCW5YeuERMmlnqo4oq8vwUpg', 'name': 'The Net Ninja'},
                {'channel_id': 'UCeVMnSShP_Iviwkknt83cww', 'name': 'Code With Mosh'},
                {'channel_id': 'UCVTlvUkGslCV_h-nSAId8Sw', 'name': 'Ben Awad'},
                {'channel_id': 'UC8butISFwT-Wl7EV0hUK0BQ', 'name': 'freeCodeCamp.org'},
            ]
        },
        'cybersecurity': {
            'pt': [
                {'channel_id': 'UCX_0WqOeErGXa3XrpGcEQJg', 'name': 'Guia do Hacker'},
                {'channel_id': 'UCjr2bPAyPV7t35MvcgT3W8Q', 'name': 'Diolinux'},
                {'channel_id': 'UCmGAFPTxR0mCH0i1Q1npRXQ', 'name': 'Hackeando'},
            ],
            'en': [
                {'channel_id': 'UC0ArlFuFYMpEewyRBzdLHiw', 'name': 'The Cyber Mentor'},
                {'channel_id': 'UCWKjg8Dbdg2PDOIj92ay_VA', 'name': 'NetworkChuck'},
                {'channel_id': 'UCa6eh7gCkpPo5XXUDfygQQA', 'name': 'John Hammond'},
                {'channel_id': 'UClcE-kVhqyiHCcjYwcpfj9w', 'name': 'LiveOverflow'},
                {'channel_id': 'UCa6eh7gCkpPo5XXUDfygQQA', 'name': 'IppSec'},
                {'channel_id': 'UC9x0AN7BWHpCDHSm9NiJFJQ', 'name': 'Computerphile'},
                {'channel_id': 'UCgTNupxATBfWmfehv21ym-g', 'name': 'NahamSec'},
            ]
        }
    }
    
    def __init__(self, api_key=None):
        """Initialize YouTube service with API key"""
        self.api_key = api_key or current_app.config.get('YOUTUBE_API_KEY')
        self.youtube = None
        if self.api_key:
            try:
                self.youtube = build('youtube', 'v3', developerKey=self.api_key)
            except Exception as e:
                current_app.logger.error(f"Failed to initialize YouTube API: {e}")
    
    def is_enabled(self):
        """Check if YouTube integration is enabled"""
        return self.youtube is not None and current_app.config.get('YOUTUBE_ENABLED', False)
    
    def get_curated_channels(self, category=None, language=None):
        """
        Get list of curated channels
        
        Args:
            category: 'programming' or 'cybersecurity' (optional)
            language: 'pt' or 'en' (optional)
        
        Returns:
            List of channel dictionaries
        """
        channels = []
        
        if category:
            categories = [category] if category in self.CURATED_CHANNELS else []
        else:
            categories = list(self.CURATED_CHANNELS.keys())
        
        for cat in categories:
            if language:
                languages = [language] if language in self.CURATED_CHANNELS[cat] else []
            else:
                languages = list(self.CURATED_CHANNELS[cat].keys())
            
            for lang in languages:
                for channel in self.CURATED_CHANNELS[cat][lang]:
                    channels.append({
                        **channel,
                        'category': cat,
                        'language': lang
                    })
        
        return channels
    
    def get_channel_details(self, channel_id):
        """
        Get detailed information about a channel
        
        Args:
            channel_id: YouTube channel ID
        
        Returns:
            Dictionary with channel details
        """
        if not self.youtube:
            return None
        
        try:
            request = self.youtube.channels().list(
                part='snippet,statistics,brandingSettings',
                id=channel_id
            )
            response = request.execute()
            
            if not response.get('items'):
                return None
            
            channel = response['items'][0]
            snippet = channel['snippet']
            statistics = channel.get('statistics', {})
            
            return {
                'channel_id': channel_id,
                'title': snippet['title'],
                'description': snippet['description'],
                'thumbnail_url': snippet['thumbnails']['high']['url'],
                'subscriber_count': int(statistics.get('subscriberCount', 0)),
                'video_count': int(statistics.get('videoCount', 0)),
                'view_count': int(statistics.get('viewCount', 0)),
                'published_at': snippet['publishedAt']
            }
        except HttpError as e:
            current_app.logger.error(f"YouTube API error: {e}")
            return None
    
    def get_channel_videos(self, channel_id, max_results=20, page_token=None):
        """
        Get videos from a channel
        
        Args:
            channel_id: YouTube channel ID
            max_results: Maximum number of results (default: 20)
            page_token: Pagination token (optional)
        
        Returns:
            Dictionary with videos and next page token
        """
        if not self.youtube:
            return {'videos': [], 'next_page_token': None}
        
        try:
            # First, get the uploads playlist ID
            request = self.youtube.channels().list(
                part='contentDetails',
                id=channel_id
            )
            response = request.execute()
            
            if not response.get('items'):
                return {'videos': [], 'next_page_token': None}
            
            uploads_playlist_id = response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
            
            # Get videos from the uploads playlist
            request = self.youtube.playlistItems().list(
                part='snippet',
                playlistId=uploads_playlist_id,
                maxResults=max_results,
                pageToken=page_token
            )
            response = request.execute()
            
            videos = []
            video_ids = []
            
            for item in response.get('items', []):
                video_ids.append(item['snippet']['resourceId']['videoId'])
            
            # Get detailed video information
            if video_ids:
                video_details = self.get_video_details(video_ids)
                videos = video_details
            
            return {
                'videos': videos,
                'next_page_token': response.get('nextPageToken')
            }
        except HttpError as e:
            current_app.logger.error(f"YouTube API error: {e}")
            return {'videos': [], 'next_page_token': None}
    
    def search_videos(self, query, max_results=20, page_token=None, category=None):
        """
        Search for videos
        
        Args:
            query: Search query
            max_results: Maximum number of results (default: 20)
            page_token: Pagination token (optional)
            category: Filter by category (optional)
        
        Returns:
            Dictionary with videos and next page token
        """
        if not self.youtube:
            return {'videos': [], 'next_page_token': None}
        
        try:
            # Add category to query if specified
            search_query = query
            if category:
                search_query = f"{query} {category}"
            
            request = self.youtube.search().list(
                part='snippet',
                q=search_query,
                type='video',
                maxResults=max_results,
                pageToken=page_token,
                videoDuration='any',
                relevanceLanguage='en'  # Can be adjusted based on preference
            )
            response = request.execute()
            
            video_ids = [item['id']['videoId'] for item in response.get('items', [])]
            
            # Get detailed video information
            videos = []
            if video_ids:
                videos = self.get_video_details(video_ids)
            
            return {
                'videos': videos,
                'next_page_token': response.get('nextPageToken')
            }
        except HttpError as e:
            current_app.logger.error(f"YouTube API error: {e}")
            return {'videos': [], 'next_page_token': None}
    
    def get_video_details(self, video_ids):
        """
        Get detailed information for multiple videos
        
        Args:
            video_ids: List of YouTube video IDs or single video ID
        
        Returns:
            List of video dictionaries
        """
        if not self.youtube:
            return []
        
        # Handle single video ID
        if isinstance(video_ids, str):
            video_ids = [video_ids]
        
        try:
            request = self.youtube.videos().list(
                part='snippet,contentDetails,statistics',
                id=','.join(video_ids)
            )
            response = request.execute()
            
            videos = []
            for item in response.get('items', []):
                snippet = item['snippet']
                content_details = item['contentDetails']
                statistics = item.get('statistics', {})
                
                # Parse duration
                duration_iso = content_details['duration']
                duration_seconds = int(isodate.parse_duration(duration_iso).total_seconds())
                
                # Get best thumbnail
                thumbnails = snippet['thumbnails']
                thumbnail_url = thumbnails.get('high', thumbnails.get('medium', thumbnails.get('default', {})))
                
                videos.append({
                    'youtube_id': item['id'],
                    'title': snippet['title'],
                    'description': snippet['description'],
                    'thumbnail_url': thumbnail_url.get('url', ''),
                    'duration': duration_seconds,
                    'view_count': int(statistics.get('viewCount', 0)),
                    'like_count': int(statistics.get('likeCount', 0)),
                    'published_at': snippet['publishedAt'],
                    'channel_id': snippet['channelId'],
                    'channel_title': snippet['channelTitle'],
                    'tags': snippet.get('tags', [])
                })
            
            return videos
        except HttpError as e:
            current_app.logger.error(f"YouTube API error: {e}")
            return []
    
    def get_trending_videos(self, category=None, language='en', max_results=20):
        """
        Get trending videos in a category
        
        Args:
            category: 'programming' or 'cybersecurity' (optional)
            language: Language code (default: 'en')
            max_results: Maximum number of results (default: 20)
        
        Returns:
            List of video dictionaries
        """
        # For trending, we'll get videos from curated channels
        channels = self.get_curated_channels(category=category, language=language)
        
        all_videos = []
        for channel in channels[:5]:  # Limit to first 5 channels to avoid quota issues
            result = self.get_channel_videos(channel['channel_id'], max_results=5)
            all_videos.extend(result['videos'])
        
        # Sort by view count and published date
        all_videos.sort(key=lambda x: (x['view_count'], x['published_at']), reverse=True)
        
        return all_videos[:max_results]
    
    @staticmethod
    def parse_duration(duration_str):
        """
        Parse YouTube duration string (ISO 8601) to seconds
        
        Args:
            duration_str: Duration string (e.g., 'PT4M13S')
        
        Returns:
            Duration in seconds
        """
        try:
            duration = isodate.parse_duration(duration_str)
            return int(duration.total_seconds())
        except:
            return 0
    
    @staticmethod
    def format_duration(seconds):
        """
        Format seconds to human-readable duration
        
        Args:
            seconds: Duration in seconds
        
        Returns:
            Formatted duration string (e.g., '4:13' or '1:23:45')
        """
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{secs:02d}"
        else:
            return f"{minutes}:{secs:02d}"
    
    @staticmethod
    def format_view_count(count):
        """
        Format view count to human-readable format
        
        Args:
            count: View count number
        
        Returns:
            Formatted string (e.g., '1.2M', '543K')
        """
        if count >= 1_000_000:
            return f"{count / 1_000_000:.1f}M"
        elif count >= 1_000:
            return f"{count / 1_000:.1f}K"
        else:
            return str(count)
