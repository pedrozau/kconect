import pytest
from app import create_app, db
from app.models import Video

@pytest.fixture
def client():
    flask_app = create_app('development')
    flask_app.config['TESTING'] = True
    flask_app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with flask_app.test_client() as client:
        with flask_app.app_context():
            db.create_all()
            yield client

def test_status(client):
    rv = client.get('/api/status')
    assert rv.status_code == 200
    assert rv.json['status'] == 'ok'

def test_empty_videos(client):
    rv = client.get('/api/videos')
    assert rv.status_code == 200
    assert rv.json == []

def test_add_video_and_list(client):
    # Manually add a video record
    from app.models import Video
    v = Video(path='/tmp/test.mp4', filename='test.mp4', size=1000, format='mp4')
    db.session.add(v)
    db.session.commit()
    
    rv = client.get('/api/videos')
    assert len(rv.json) == 1
    assert rv.json[0]['filename'] == 'test.mp4'
