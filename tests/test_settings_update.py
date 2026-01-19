"""
Test Settings Update
====================

Tests for the /api/settings POST endpoint.
"""

import unittest
import sys
import json
import os
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app, db
from app.models import Settings

class TestSettingsUpdate(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_update_settings_valid(self):
        """Test updating settings with a valid directory"""
        # Use a directory that definitely exists
        valid_dir = os.getcwd()
        
        response = self.client.post('/api/settings', json={
            'video_dir': valid_dir
        })
        
        self.assertEqual(response.status_code, 200)
        
        # Verify it was saved
        saved_val = Settings.get_value('VIDEO_DIR')
        self.assertEqual(saved_val, valid_dir)

    def test_update_settings_invalid(self):
        """Test updating settings with an invalid directory"""
        invalid_dir = '/path/to/non/existent/directory'
        
        response = self.client.post('/api/settings', json={
            'video_dir': invalid_dir
        })
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Directory does not exist')

if __name__ == '__main__':
    unittest.main()
