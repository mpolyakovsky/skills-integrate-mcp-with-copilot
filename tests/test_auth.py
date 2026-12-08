import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import app as app_module


class TeacherAuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.credentials_file = Path(self.temp_dir.name) / "teachers.json"
        self.original_activities = copy.deepcopy(app_module.activities)
        self.original_sessions = app_module.active_sessions
        self.original_credentials_file = app_module.TEACHERS_FILE

        app_module.active_sessions = {}
        app_module.TEACHERS_FILE = self.credentials_file
        self.client = TestClient(app_module.app)

    def tearDown(self):
        self.client.close()
        app_module.activities.clear()
        app_module.activities.update(self.original_activities)
        app_module.active_sessions = self.original_sessions
        app_module.TEACHERS_FILE = self.original_credentials_file
        self.temp_dir.cleanup()

    def add_teacher(self, username="teacher", password="correct horse battery"):
        salt, password_hash = app_module.hash_password(password)
        self.credentials_file.write_text(
            json.dumps({username: {"salt": salt, "password_hash": password_hash}}),
            encoding="utf-8",
        )

    def test_activity_list_is_public_but_registration_changes_require_login(self):
        participants = list(app_module.activities["Chess Club"]["participants"])

        self.assertEqual(self.client.get("/activities").status_code, 200)
        signup = self.client.post(
            "/activities/Chess Club/signup",
            params={"email": "newstudent@mergington.edu"},
        )
        unregister = self.client.delete(
            "/activities/Chess Club/unregister",
            params={"email": participants[0]},
        )

        self.assertEqual(signup.status_code, 401)
        self.assertEqual(unregister.status_code, 401)
        self.assertEqual(app_module.activities["Chess Club"]["participants"], participants)

    def test_teacher_can_sign_in_manage_registrations_and_sign_out(self):
        self.add_teacher()

        login = self.client.post(
            "/auth/login",
            json={"username": "teacher", "password": "correct horse battery"},
        )
        self.assertEqual(login.status_code, 200)
        self.assertIn("HttpOnly", login.headers["set-cookie"])
        self.assertIn("SameSite=strict", login.headers["set-cookie"])
        self.assertTrue(self.client.get("/auth/session").json()["authenticated"])

        signup = self.client.post(
            "/activities/Chess Club/signup",
            params={"email": "newstudent@mergington.edu"},
        )
        self.assertEqual(signup.status_code, 200)

        unregister = self.client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "newstudent@mergington.edu"},
        )
        self.assertEqual(unregister.status_code, 200)

        self.assertEqual(self.client.post("/auth/logout").status_code, 200)
        self.assertFalse(self.client.get("/auth/session").json()["authenticated"])
        self.assertEqual(
            self.client.post(
                "/activities/Chess Club/signup",
                params={"email": "newstudent@mergington.edu"},
            ).status_code,
            401,
        )

    def test_login_rejects_bad_credentials_and_reports_missing_setup(self):
        missing_setup = self.client.post(
            "/auth/login",
            json={"username": "teacher", "password": "password"},
        )
        self.assertEqual(missing_setup.status_code, 503)

        self.add_teacher()
        invalid_login = self.client.post(
            "/auth/login",
            json={"username": "teacher", "password": "wrong password"},
        )
        self.assertEqual(invalid_login.status_code, 401)


if __name__ == "__main__":
    unittest.main()
