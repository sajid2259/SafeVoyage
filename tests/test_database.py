import unittest
from database.database import initialize_database, fetch_one

class DatabaseTest(unittest.TestCase):
    def test_database_initializes(self):
        initialize_database()
        row = fetch_one("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        self.assertIsNotNone(row)

if __name__ == '__main__':
    unittest.main()
