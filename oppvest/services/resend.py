# pylint: disable=missing-module-docstring, missing-function-docstring, line-too-long, too-many-branches, too-many-return-statements, fixme

import os
import requests

TIMEOUT = (2, 4)

PROVIDER = os.getenv("FEEDBACK_PROVIDER", "resend").lower()
TO = os.getenv("FEEDBACK_TO")
FROM = os.getenv("FEEDBACK_FROM")
API_KEY = os.getenv("RESEND_API_KEY")


def rs_has_config():
    return bool(API_KEY and PROVIDER == "resend" and TO and FROM)


def rs_send_via_resend(subject: str, html: str, text: str, reply_to: str | None = None):
    """
    POST https://api.resend.com/emails
    Success: 200 with {"id": "..."}.
    """
    if not rs_has_config():
        return 500, {"error": "resend_misconfigured"}

    payload = {
        "from": FROM,
        "to": TO,
        "subject": subject,
        "html": html,
        "text": text
    }

    if reply_to:
        payload["reply_to"] = [reply_to]

    r = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=TIMEOUT,
        allow_redirects=False,
    )
    return r.status_code, (r.json() if r.content and 200 <= r.status_code < 300 else {})


def rs_send_feedback_email(subject: str, html: str, text: str, reply_to: str | None = None):
    return rs_send_via_resend(subject, html, text, reply_to=reply_to)
