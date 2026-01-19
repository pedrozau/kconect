import pytest
from app import create_app, db
from app.models import Video, History

@pytest.fixture
def client():
    flask_app = create_app('development')
    flask_app.config['TESTING'] = True
    flask_app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with flask_app.test_client() as client:
        with flask_app.app_context():
            db.create_all()
            yield client

class TestHistory:
    @pytest.fixture(autouse=True)
    def setup(self, client):
        # Create a test video
        video = Video.query.filter_by(path='/tmp/test_history.mp4').first()
        if not video:
            video = Video(
                path='/tmp/test_history.mp4',
                filename='test_history.mp4',
                size=1024,
                duration=100
            )
            db.session.add(video)
            db.session.commit()
        self.video_id = video.id

    def test_update_history_frontend_style(self, client):
        """Test updating history using the URL structure used by the frontend."""
        # Frontend sends POST to /api/history/<id> with position in body
        response = client.post(f'/api/history/{self.video_id}', json={'position': 50.5})
        
        # This is expected to fail currently (405 Method Not Allowed)
        # because the route is defined as GET only for this URL pattern
        # or 404 if it doesn't match at all.
        # The existing POST route is /api/history (without ID)
        
        assert response.status_code == 200
        
        # Verify it was saved
        with client.application.app_context():
            hist = History.query.filter_by(video_id=self.video_id).first()
            assert hist is not None
            assert hist.position_seconds == 50.5

    def test_get_history(self, client):
        """Test getting history."""
        # First clean up any existing history, then create new history
        with client.application.app_context():
            # Delete any existing history for this video
            History.query.filter_by(video_id=self.video_id).delete()
            db.session.commit()
            
            # Create new history
            hist = History(video_id=self.video_id, position_seconds=30.0)
            db.session.add(hist)
            db.session.commit()
            
        response = client.get(f'/api/history/{self.video_id}')
        assert response.status_code == 200
        assert response.json['position'] == 30.0
