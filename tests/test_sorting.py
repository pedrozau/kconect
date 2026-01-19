"""
Test Sorting Logic
==================

Tests for the natural sorting logic.
"""

import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.sorting import natural_sort_key

class TestNaturalSort(unittest.TestCase):
    def test_numeric_sorting(self):
        """Test basic numeric sorting"""
        files = ['file1.txt', 'file10.txt', 'file2.txt']
        files.sort(key=natural_sort_key)
        self.assertEqual(files, ['file1.txt', 'file2.txt', 'file10.txt'])

    def test_mixed_content(self):
        """Test mixed text and numbers"""
        files = ['ep1_part1.mp4', 'ep1_part10.mp4', 'ep1_part2.mp4']
        files.sort(key=natural_sort_key)
        self.assertEqual(files, ['ep1_part1.mp4', 'ep1_part2.mp4', 'ep1_part10.mp4'])

    def test_no_numbers(self):
        """Test sorting without numbers"""
        files = ['b.txt', 'a.txt', 'c.txt']
        files.sort(key=natural_sort_key)
        self.assertEqual(files, ['a.txt', 'b.txt', 'c.txt'])

    def test_complex_names(self):
        """Test complex filenames"""
        files = ['v1.0.2', 'v1.0.10', 'v1.0.1']
        files.sort(key=natural_sort_key)
        self.assertEqual(files, ['v1.0.1', 'v1.0.2', 'v1.0.10'])

if __name__ == '__main__':
    unittest.main()
