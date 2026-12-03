import json
from django.test import TestCase

class AuthApiTests(TestCase):
    def test_login_success_and_unauthorized(self):
        response = self.client.post("/api/auth/login/", json.dumps({"username": "demo", "password": "demo123"}), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access_token", response.json())

        bad = self.client.post("/api/auth/login/", json.dumps({"username": "demo", "password": "bad"}), content_type="application/json")
        self.assertEqual(bad.status_code, 401)
