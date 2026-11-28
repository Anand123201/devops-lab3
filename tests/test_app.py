import os
import unittest
from app import app

class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_items(self):
        response = self.client.get("/api/items")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["items"]), 2)

if __name__ == "__main__":
    unittest.main()
