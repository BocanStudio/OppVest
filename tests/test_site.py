"""Regression checks using the real Flask routes and offline provider transport."""

import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import requests

from dev.site import create_app
from oppvest.services import kpi


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.scenario = patch.dict(os.environ, {"OPPVEST_FAKE_SCENARIO": "success"})
        self.scenario.start()
        self.addCleanup(self.scenario.stop)
        kpi._CACHE.clear()
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_home_renders_existing_content(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Opportunity awaits.", response.data)
        self.assertIn(b"sample provider data. No email is sent.", response.data)
        self.assertEqual(response.headers["X-OppVest-Providers"], "fake-local-only")

    def test_compiled_css_is_served(self):
        css = Path("apps/site/static/css/main.css")
        self.assertTrue(css.is_file(), "Build CSS with npm run build:css before tests")
        response = self.client.get("/static/css/main.css")
        self.addCleanup(response.close)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"tailwindcss", response.data)
        self.assertIn(b".text-4xl", response.data)

    def test_kpi_uses_all_four_offline_providers(self):
        response = self.client.get("/api/kpi")
        self.assertEqual(response.status_code, 200)
        data = response.json["data"]
        self.assertEqual(data["mc_subscribed"], 5)
        self.assertEqual(data["mc_pending"], 2)
        self.assertEqual(data["resend_total_sent"], 1)
        self.assertEqual(data["gh_last_commit"]["sha"], "0000000")
        self.assertEqual(data["gh_last_release"], "v0.0-local-sample")
        self.assertTrue(data["do_ok"])

    def test_kpi_survives_provider_outage(self):
        with patch.dict(os.environ, {"OPPVEST_FAKE_SCENARIO": "unavailable"}):
            response = self.client.get("/api/kpi")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json["ok"])
        self.assertIn("mc_error", response.json["data"])
        self.assertIn("resend_error", response.json["data"])
        self.assertFalse(response.json["data"]["do_ok"])

    def test_subscribe_json_and_form_use_pending_confirmation(self):
        for payload in ({"json": {"email": "tester@example.invalid"}},
                        {"data": {"EMAIL": "tester@example.invalid"}}):
            with self.subTest(payload=payload):
                response = self.client.post("/subscribe", **payload)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json, {"ok": True, "info": "pending_or_updated"})

    def test_subscribe_requires_email(self):
        response = self.client.post("/subscribe", json={})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json["error"], "missing_email")

    def test_feedback_success_uses_fake_delivery(self):
        response = self.client.post("/feedback", json={
            "email": "tester@example.invalid", "message": "Local sample feedback only."
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"ok": True})

    def test_feedback_rejects_invalid_input_before_delivery(self):
        for payload, error in (({}, "missing_fields"),
                               ({"company": "bot"}, "bot_detected"),
                               ({"email": "tester@example.invalid", "message": "short"}, "invalid_length")):
            with self.subTest(error=error):
                response = self.client.post("/feedback", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json["error"], error)

    def test_unknown_provider_request_is_blocked(self):
        with self.assertRaisesRegex(requests.ConnectionError, "Offline providers blocked"):
            requests.get("https://example.invalid/unexpected", timeout=1)

    def test_inherited_credentials_are_replaced(self):
        from dev.fake_providers import FAKE_ENV, install
        with patch.dict(os.environ, {"RESEND_API_KEY": "inherited-token"}):
            install()
            self.assertEqual(os.environ["RESEND_API_KEY"], FAKE_ENV["RESEND_API_KEY"])
            self.assertEqual(os.environ["OPPVEST_LOAD_DOTENV"], "0")

    def test_production_entrypoint_does_not_install_fake_transport(self):
        script = """
import requests
from apps.site import create_app
app = create_app()
response = app.test_client().get('/')
assert response.status_code == 200
assert 'X-OppVest-Providers' not in response.headers
assert b'sample provider data. No email is sent.' not in response.data
assert requests.sessions.Session.request.__module__ == 'requests.sessions'
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=10,
                       env={"OPPVEST_LOAD_DOTENV": "0", "PATH": os.environ["PATH"]})

    def test_dotenv_loading_can_be_disabled(self):
        script = """
from unittest.mock import patch
with patch('dotenv.load_dotenv', side_effect=AssertionError('dotenv must not load')):
    import apps.site
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=10,
                       env={"OPPVEST_LOAD_DOTENV": "0", "PATH": os.environ["PATH"]})

    def test_production_keeps_dotenv_loading_by_default(self):
        script = """
from unittest.mock import patch
with patch('dotenv.load_dotenv') as load:
    import apps.site
    load.assert_called_once()
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=10,
                       env={"PATH": os.environ["PATH"]})


if __name__ == "__main__":
    unittest.main()
