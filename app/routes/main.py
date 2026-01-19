from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html', active_page='home')

@main_bp.route('/player/<int:video_id>')
def player(video_id):
    return render_template('player.html', video_id=video_id)

@main_bp.route('/settings')
def settings():
    return render_template('settings.html', active_page='settings')

@main_bp.route('/player-demo')
def player_demo():
    """Demo page for testing advanced video player"""
    return render_template('player-demo.html')

@main_bp.route('/mesh')
def mesh():
    """Mesh network dashboard"""
    return render_template('mesh.html', active_page='mesh')

@main_bp.route('/youtube')
def youtube():
    """YouTube browse page"""
    return render_template('youtube.html', active_page='youtube')

@main_bp.route('/youtube/channel/<channel_id>')
def youtube_channel(channel_id):
    """YouTube channel detail page"""
    return render_template('youtube_channel.html', channel_id=channel_id)

@main_bp.route('/youtube/player/<youtube_id>')
def youtube_player(youtube_id):
    """YouTube video player page"""
    return render_template('youtube_player.html', youtube_id=youtube_id)

