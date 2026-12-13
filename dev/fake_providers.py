"""Offline Requests transport for exercising the real site's provider code.

Installing this replaces Requests transport for the entire local process. Unknown
URLs fail closed. No request reaches a socket, including with inherited tokens.
"""

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

import requests

FIXTURES = json.loads(
    (Path(__file__).parent / "fixtures" / "providers.json").read_text(encoding="utf-8")
)

FAKE_ENV = {
    "OPPVEST_LOAD_DOTENV": "0",
    "SECRET_KEY": "local-fake-provider-session-key",
    "MAILCHIMP_API_KEY": "local-not-a-key",
    "MAILCHIMP_SERVER_PREFIX": "local",
    "MAILCHIMP_LIST_ID": "sample-audience",
    "FEEDBACK_PROVIDER": "resend",
    "FEEDBACK_FROM": "local@example.invalid",
    "FEEDBACK_TO": "feedback@example.invalid",
    "RESEND_API_KEY": "local-not-a-key",
    "GITHUB_OWNER": "local",
    "GITHUB_REPO": "oppvest-fixture",
    "GITHUB_TOKEN": "local-not-a-token",
    "DO_API_TOKEN": "local-not-a-token",
    "DO_APP_ID": "sample-app",
}


def fake_request(session, method, url, **kwargs):
    """Return a fixed provider response, or reject an unexpected call."""
    parsed = urlsplit(url)
    method = method.upper()
    path = parsed.path
    fixture = None
    host = parsed.netloc

    if parsed.scheme == "https" and host == "local.api.mailchimp.com":
        if method == "GET" and path == "/3.0/lists/sample-audience":
            fixture = "mailchimp_list"
        elif method == "GET" and path == "/3.0/lists/sample-audience/members":
            fixture = "mailchimp_pending"
        elif method in ("GET", "PUT", "PATCH") and path.startswith(
            "/3.0/lists/sample-audience/members/"
        ):
            fixture = "mailchimp_member"
    elif parsed.scheme == "https" and host == "api.resend.com" and path == "/emails":
        fixture = {"GET": "resend_list", "POST": "resend_sent"}.get(method)
    elif parsed.scheme == "https" and host == "api.github.com" and method == "GET":
        fixture = {
            "/repos/local/oppvest-fixture": "github_repo",
            "/repos/local/oppvest-fixture/releases/latest": "github_release",
            "/repos/local/oppvest-fixture/commits/master": "github_commit",
            "/repos/local/oppvest-fixture/pulls": "github_pulls",
            "/repos/local/oppvest-fixture/issues": "github_issues",
        }.get(path)
    elif (
        parsed.scheme == "https"
        and host == "api.digitalocean.com"
        and method == "GET"
        and path == "/v2/apps/sample-app/deployments"
    ):
        fixture = "digitalocean_deployments"

    if fixture is None:
        raise requests.ConnectionError("Offline providers blocked an unexpected request")

    response = requests.Response()
    response.url = url
    response.headers["Content-Type"] = "application/json"
    unavailable = os.getenv("OPPVEST_FAKE_SCENARIO", "success") == "unavailable"
    response.status_code = 503 if unavailable else 200
    body = {"error": "sample_provider_unavailable"} if unavailable else FIXTURES[fixture]
    response._content = json.dumps(body).encode("utf-8")
    return response


def install():
    """Install before importing the Flask site or its module-level clients."""
    if os.getenv("OPPVEST_FAKE_SCENARIO", "success") not in ("success", "unavailable"):
        raise ValueError("OPPVEST_FAKE_SCENARIO must be success or unavailable")
    os.environ.update(FAKE_ENV)
    requests.sessions.Session.request = fake_request
