"""
Test API Directories Endpoint
=============================

Tests for the /api/system/directories endpoint.
"""

import unittest
import sys
import json
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import create_app

class TestApiDirectories(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.ctx.pop()

    def test_get_system_directories(self):
        """Test retrieving system directories via API"""
        response = self.client.get('/api/system/directories')
        
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        
        # Verify structure
        self.assertIn('os', data)
        self.assertIn('directories', data)
        
        # Verify common directories exist
        dirs = data['directories']
        self.assertIn('home', dirs)
        self.assertIn('downloads', dirs)
        
        # Verify path structure
        home = dirs['home']
        self.assertIn('path', home)
        self.assertIn('name', home)
        self.assertTrue(home['exists'])

if __name__ == '__main__':
    unittest.main()
