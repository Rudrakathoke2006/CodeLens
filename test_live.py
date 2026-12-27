import sqlite3
import tempfile
import unittest
from live import analyze, record, Path

class Tests(unittest.TestCase):
    def test_route(self):
        for receiver, expected in [('api', True), ('other', False)]:
            code = f'from fastapi import FastAPI as F\napi=F()\n@{receiver}.get("/")\ndef endpoint(): pass'
            self.assertEqual('get' in analyze(code), expected)

    def test_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            db = sqlite3.connect(':memory:')
            for code in ['import redis', 'import redis', '# import redis', 'def (']:
                (root/'sample.py').write_text(code)
                record(db, root)
            rows = db.execute('SELECT data FROM scans ORDER BY id').fetchall()
            self.assertEqual(len(rows), 3)
            self.assertIn('redis', rows[0][0])
            self.assertNotIn('redis', rows[1][0])
            self.assertIn('SyntaxError', rows[2][0])
