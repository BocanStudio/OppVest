import os
import hashlib
import json
import requests

from flask import Blueprint, render_template, request, jsonify
from .content.landing import landing_content
from .services.kpi import aggregate_kpi

bp = Blueprint("main", __name__)


# mailchimp helper code
API_KEY = os.getenv("MAILCHIMP_API_KEY")
DC = os.getenv("MAILCHIMP_SERVER_PREFIX")
LIST_ID = os.getenv("MAILCHIMP_LIST_ID")
AUTH = ("anystring", API_KEY) if API_KEY else None
BASE = f"https://{DC}.api.mailchimp.com/3.0" if DC else None


def _hash(email: str) -> str:
    import hashlib
    return hashlib.md5(email.strip().lower().encode("utf-8")).hexdigest()


def mc_upsert_pending(email: str, tags=None):
    url = f"{BASE}/lists/{LIST_ID}/members/{_hash(email)}"
    payload = {"email_address": email, "status_if_new": "pending"}
    if tags:
        payload["tags"] = tags
    r = requests.put(url, auth=AUTH, headers={
                     "Content-Type": "application/json"}, data=json.dumps(payload), timeout=10)
    return r.status_code, (r.json() if r.content else {})


def mc_get_member(email: str):
    url = f"{BASE}/lists/{LIST_ID}/members/{_hash(email)}"
    r = requests.get(url, auth=AUTH, timeout=10)
    return r.status_code, (r.json() if r.content else {})


def mc_resend_confirmation(email: str):
    url = f"{BASE}/lists/{LIST_ID}/members/{_hash(email)}/actions/resend-confirmation"
    r = requests.post(url, auth=AUTH, timeout=10)
    return r.status_code, (r.json() if r.content else {})


def mc_patch_status(email: str, status: str):
    url = f"{BASE}/lists/{LIST_ID}/members/{_hash(email)}"
    payload = {"status": status}
    r = requests.patch(url, auth=AUTH, headers={
                       "Content-Type": "application/json"}, data=json.dumps(payload), timeout=10)
    return r.status_code, (r.json() if r.content else {})


# resend helper code
FEEDBACK_PROVIDER = os.getenv("FEEDBACK_PROVIDER", "resend").lower()
FEEDBACK_TO = os.getenv("FEEDBACK_TO")
FEEDBACK_FROM = os.getenv("FEEDBACK_FROM")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")


def send_via_resend(subject: str, html: str, text: str, reply_to: str | None = None):
    """
    POST https://api.resend.com/emails
    Success: 200 with {"id": "..."}.
    """
    if not RESEND_API_KEY or not FEEDBACK_FROM or not FEEDBACK_TO:
        return 500, {"error": "resend_misconfigured"}

    payload = {
        "from": FEEDBACK_FROM,
        "to": [FEEDBACK_TO],
        "subject": subject,
        "html": html,
        "text": text
    }

    if reply_to:
        payload["reply_to"] = [reply_to]

    r = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json",
        },
        data=json.dumps(payload),
        timeout=10,
    )
    return r.status_code, (r.json() if r.content else {})


def send_feedback_email(subject: str, html: str, text: str, reply_to: str | None = None):
    return send_via_resend(subject, html, text, reply_to=reply_to)


@bp.get("/")
def index():
    return render_template("index.html", **landing_content)


@bp.post("/subscribe")
def subscribe():

    # debug
    print("CONTENT-TYPE:", request.content_type)
    print("FORM:", dict(request.form))

    data = request.get_json(silent=True) or {}

    email = (
        request.form.get("email")
        or request.form.get("EMAIL")
        or data.get("email")
        or ""
    )
    email = email.strip().lower()

    # debug
    print("EXTRACTED EMAIL:", email)

    if not email:
        return jsonify({"ok": False, "error": "missing_email"}), 400

    if not (API_KEY and DC and LIST_ID):
        return jsonify({"ok": False, "error": "server_misconfigured"}), 500

    # debug
    print(
        f"[SUBSCRIBE] email={email} dc={DC} list={LIST_ID} key*={str(API_KEY)[-6:]}")

    # try idempotent upsert to 'pending'
    status, body = mc_upsert_pending(email, tags=["OppVest-Landing"])

    # debug
    print("[MC upsert]", status, body if status >= 400 else "{ok}")

    if 200 <= status < 300:

        mc_state = (body or {}).get("status")

        # debug
        print("[MC state after upsert]", mc_state)

        if mc_state == "pending":
            return jsonify({"ok": True, "info": "pending_or_updated"}), 200

        if mc_state == "subscribed":
            return jsonify({"ok": True, "info": "already_subscribed"}), 200

        if mc_state == "unsubscribed":

            # change state to pending to restart opt-in
            ps, pb = mc_patch_status(email, "pending")

            # debug
            print("[MC patch->pending]", ps, pb)

            if 200 <= ps < 300:
                return jsonify({"ok": True, "info": "reinvited"}), 200
            return jsonify({"ok": False, "error": "retry_failed", "detail": pb}), 400

        if mc_state in ("cleaned", "archived"):
            return jsonify({"ok": False, "error": f"member_{mc_state}", "detail": "Cannot send confirmation to this address."}), 400

        # if body does not include status, GET status
        m_status, member = mc_get_member(email)
        mc_state = (member or {}).get("status")

        # debug
        print("[MC get after 2xx]", m_status, {"status": mc_state})

        if mc_state == "pending":
            return jsonify({"ok": True, "info": "pending_or_updated"}), 200

        if mc_state == "subscribed":
            return jsonify({"ok":
                            True, "info": "already_subscribed"}), 200

        if mc_state == "unsubscribed":
            ps, pb = mc_patch_status(email, "pending")

            # debug
            print("[MC patch->pending]", ps, pb)

            if 200 <= ps < 300:
                return jsonify({"ok": True, "info": "reinvited"}), 200
            return jsonify({"ok": False, "error": "retry_failed", "detail": pb}), 400
        if mc_state in ("cleaned", "archived"):
            return jsonify({"ok": False, "error": f"member_{mc_state}", "detail": "Cannot send confirmation to this addresss."}), 400

        return jsonify({"ok": True, "info": "pending_or_updated"}), 200

    # handle "member exists" by branching on current state
    title = (body or {}).get("title", "")
    detail = (body or {}).get("detail", "")

    if title == "Member Exists":
        m_status, member = mc_get_member(email)
        state = (member or {}).get("status")

        # debug
        print("[MC get]", m_status, {"status": state})

        if state == "pending":

            # resend confirmation email (may be throttled)
            rs, rb = mc_resend_confirmation(email)

            # debug
            print("[MC resend]", rs, rb if rs >= 400 else "{ok}")
            if 200 <= rs < 300:
                return jsonify({"ok": True, "info": "resent"}), 200

            # if throttled, still treat as okay and send helpful message
            return jsonify({"ok": True, "info": "already_pending"}), 200

        if state == "subscribed":
            return jsonify({"ok": True, "info": "already_subscribed"}), 200

        if state == "unsubscribed":

            # change state to pending to restart opt-in
            ps, pb = mc_patch_status(email, "pending")

            # debug
            print("[MC patch->pending]", ps, pb if ps >= 400 else "{ok}")

            if 200 <= ps < 300:
                return jsonify({"ok": True, "info": "reinvented"}), 200
            return jsonify({"ok": False, "error": "retry_failed", "detail": pb}), 400

        if state in ("cleaned", "archived"):
            return jsonify({"ok": False, "error": f"member_{state}", "detail": "We can't send mail to this address (cleaned/archived)."}), 400

        # unknown state
        return jsonify({"ok": False, "error": "member_exists", "detail": detail}), 400

    # any other error
    return jsonify({"ok": False, "error": title or "mailchimp_error", "detail": detail}), 400


@bp.post("/feedback")
def feedback():
    data = request.get_json(silent=True) or {}
    name = (request.form.get("name") or data.get("name") or "").strip()
    email = (request.form.get("email") or data.get(
        "email") or "").strip().lower()
    topic = (request.form.get("topic") or data.get("topic") or "Other").strip()
    message = (request.form.get("message")
               or data.get("message") or "").strip()
    honey = (request.form.get("company") or data.get("company") or "").strip()
    url = (request.form.get("url") or data.get("url") or "").strip()

    if honey:
        return jsonify({"ok": False, "error": "bot_detected"}), 400
    if not email or not message:
        return jsonify({"ok": False, "error": "missing_fields"}), 400
    if len(message) < 10 or len(message) > 1000:
        return jsonify({"ok": False, "error": "invalid_length"}), 400

    ip = request.headers.get(
        "X-Forwarded-For", request.remote_addr) or "unknown"

    subject = f"[OppVest] Feedback - {topic}"
    safe_name = name or "Anonymous"
    safe_url = f"\nURL: {url}" if url else ""
    text = (
        f"Name: {safe_name}\nEmail: {email}\nTopic: {topic}{safe_url}\n\n"
    )
    html = f"""
    <h3>New Feedback Received</h3>
    <p><strong>Name:</strong> {safe_name}<br>
       <strong>Email:</strong> {email}<br>
       <strong>Topic:</strong> {topic}<br>
       {"<strong>URL:</strong> " + url + "<br>" if url else ""}
       <strong>IP:</strong> {ip}</p>
    <pre style="white-space:pre-wrap">{message}</pre>
    """

    status, body = send_feedback_email(subject, html, text, reply_to=email)
    print("[FEEDBACK email]", status, body)

    if status == 200 and isinstance(body, dict) and body.get("id"):
        return jsonify({"ok": True}), 200

    return jsonify({"ok": False, "error": "send_failed", "detail": body}), 500


@bp.get("/api/kpi")
def api_kpi():
    return jsonify({"ok": True, "data": aggregate_kpi()})
