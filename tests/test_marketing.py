"""Offline Flask regression checks. All HTTP transport and sockets are blocked."""
import unittest
from unittest.mock import Mock, patch

import requests

from apps.site import create_app
from oppvest.services import mailchimp, resend

EMAIL = "reader@example.invalid"
FEEDBACK = dict(email=EMAIL, topic="Idea", name="A & B", message="A <notation> and more")


def reply(code, body):
    return Mock(status_code=code, json=Mock(return_value=body), content=b"fixture", ok=code < 400)


class MarketingTest(unittest.TestCase):
    def setUp(self):
        deny = AssertionError("unexpected outbound traffic")
        self.transport = self.enterContext(patch.object(requests.sessions.Session, "send", side_effect=deny))
        self.socket = self.enterContext(patch("socket.socket", side_effect=deny))
        self.enterContext(patch.dict(mailchimp.__dict__, {"BASE": "https://example.invalid", "API_KEY": "synthetic", "LIST_ID": "test", "DC": "test", "AUTH": ("fixture", "synthetic")}))
        self.enterContext(patch.dict(resend.__dict__, {"API_KEY": "synthetic", "PROVIDER": "resend", "TO": "host@example.invalid", "FROM": "forms@example.invalid"}))
        self.client = create_app().test_client()
        self.addCleanup(self.assert_no_egress)

    def assert_no_egress(self):
        self.transport.assert_not_called()
        self.socket.assert_not_called()

    def test_public_contract_and_generated_assets(self):
        for route in ("/", "/static/css/main.css", "/static/js/main.js", "/static/img/logo.png"):
            with self.client.get(route) as response:
                self.assertEqual(response.status_code, 200, route)
                self.assertGreater(len(response.data), 100, route)
        for route in ("/subscribe", "/feedback"):
            self.assertEqual(self.client.get(route).status_code, 405)

    def test_marketing_kpis_are_retired(self):
        self.assertEqual(self.client.get("/api/kpi?_=1").status_code, 404)
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn('id="status"', page)
        self.assertIn("About the Developer", page)
        self.assertNotIn("Key Performance Indicators", page)
        self.assertNotIn('id="kpi', page)

    def test_opt_in_and_repeat(self):
        with patch.object(requests, "put", return_value=reply(201, {"status": "pending"})) as put:
            self.assertEqual(self.client.post("/subscribe", data={"EMAIL": EMAIL.upper()}).json, {"ok": True})
            self.assertEqual(self.client.post("/subscribe", json={"email": EMAIL}).json, {"ok": True})
            put.assert_called_once()
            self.assertEqual(put.call_args.kwargs["json"]["status_if_new"], "pending")
            self.assertNotIn("status", put.call_args.kwargs["json"])
            self.assertEqual(put.call_args.kwargs["timeout"], (2, 4))
            self.assertFalse(put.call_args.kwargs["allow_redirects"])

    def test_member_lifecycle_is_private(self):
        for state in ("pending", "subscribed", "unsubscribed", "cleaned", "archived"):
            with (
                self.subTest(state=state),
                patch.object(requests, "put", return_value=reply(400, {"title": "Member Exists"})),
                patch.object(requests, "get", return_value=reply(200, {"status": state})) as lookup,
                patch.object(requests, "patch", return_value=reply(200, {})) as update,
            ):
                self.client = create_app().test_client()
                response = self.client.post("/subscribe", json={"email": EMAIL})
                self.assertEqual(response.json, {"ok": True})
                lookup.assert_called_once()
                if state == "unsubscribed":
                    update.assert_called_once()
                    self.assertEqual(update.call_args.kwargs["json"], {"status": "pending"})
                else:
                    update.assert_not_called()

    def test_feedback_payload_success_and_repeat(self):
        with patch.object(requests, "post", return_value=reply(200, {"id": "fixture"})) as post:
            self.assertEqual(self.client.post("/feedback", json=FEEDBACK).json, {"ok": True})
            self.assertEqual(self.client.post("/feedback", data=FEEDBACK).status_code, 429)
            post.assert_called_once()
            options = post.call_args.kwargs
            data = options["json"]
            self.assertEqual(data["reply_to"], [EMAIL])
            self.assertIn(FEEDBACK["message"], data["text"])
            self.assertIn("&lt;notation&gt;", data["html"])
            self.assertNotIn(EMAIL, data["html"] + data["text"])
            self.assertEqual(options["timeout"], (2, 4))
            self.assertFalse(options["allow_redirects"])

    def test_invalid_bot_and_oversized_never_dispatch(self):
        for route in ("/subscribe", "/feedback"):
            for data in ([], {"email": 12}, dict(FEEDBACK, company="filled"), dict(FEEDBACK, email="invalid address")):
                self.assertEqual(self.client.post(route, json=data).status_code, 400)
            self.assertEqual(self.client.post(route, json={"email": "x" * 17000}).status_code, 413)
        for data in (dict(FEEDBACK, topic="Invalid"), dict(FEEDBACK, name="x" * 101), dict(FEEDBACK, message="short")):
            self.assertEqual(self.client.post("/feedback", json=data).status_code, 400)

    def test_provider_failures_are_generic(self):
        private = "provider diagnostic " + EMAIL
        with patch.object(requests, "put", side_effect=requests.Timeout(private)), self.assertLogs("apps.site.routes") as logs:
            res = self.client.post("/subscribe", json={"email": EMAIL})
            self.assertEqual((res.status_code, res.json), (503, {"ok": False, "error": "unavailable"}))
            self.assertNotIn(private, " ".join(logs.output))
        with patch.object(requests, "post", return_value=reply(403, {"detail": private})), self.assertLogs("apps.site.routes") as logs:
            res = self.client.post("/feedback", json=FEEDBACK)
            self.assertEqual((res.status_code, res.json), (503, {"ok": False, "error": "unavailable"}))
            self.assertNotIn(private, " ".join(logs.output))

    def test_peer_budget_does_not_trust_forwarded_for(self):
        for _ in range(30):
            self.assertEqual(self.client.post("/feedback", json={}).status_code, 400)
        res = self.client.post("/feedback", json=FEEDBACK, headers={"X-Forwarded-For": "192.0.2.10"})
        self.assertEqual(res.status_code, 429)


if __name__ == "__main__":
    unittest.main()
