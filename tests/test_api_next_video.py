"""
Test Next Video Endpoint
========================

Tests for the /api/videos/<id>/next endpoint.
"""

import unittest
import sys
from pathlib import Path
from flask import json

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app, db
from app.models import Video

class TestNextVideo(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()
        
        # Create test data
        db.create_all()
        self.v1 = Video(filename='Ep1.mp4', folder='Show', path='/tmp/Show/Ep1.mp4', size=100, duration=100)
        self.v2 = Video(filename='Ep2.mp4', folder='Show', path='/tmp/Show/Ep2.mp4', size=100, duration=100)
        self.v3 = Video(filename='Ep3.mp4', folder='Show', path='/tmp/Show/Ep3.mp4', size=100, duration=100)
        db.session.add_all([self.v1, self.v2, self.v3])
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_get_next_video(self):
        """Test getting the next video in sequence"""
        # Next after v1 should be v2
        response = self.client.get(f'/api/videos/{self.v1.id}/next')
        data = json.loads(response.data)
        self.assertEqual(data['id'], self.v2.id)
        self.assertEqual(data['filename'], 'Ep2.mp4')

    def test_get_next_video_loop(self):
        """Test looping back to start after last video"""
        # Next after v3 should be v1 (looping)
        response = self.client.get(f'/api/videos/{self.v3.id}/next')
        data = json.loads(response.data)
        self.assertEqual(data['id'], self.v1.id)
        self.assertEqual(data['filename'], 'Ep1.mp4')

if __name__ == '__main__':
    unittest.main()
