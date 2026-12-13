"""Flask marketing pages and public form endpoints."""

from html import escape
import logging

from flask import Blueprint, current_app, jsonify, render_template, request
from requests import RequestException
from werkzeug.exceptions import RequestEntityTooLarge

from oppvest.services.kpi import aggregate_kpi
from oppvest.services.mailchimp import (
    mc_get_member,
    mc_has_config,
    mc_patch_status,
    mc_upsert_pending,
)
from oppvest.services.resend import rs_send_feedback_email

from .content.landing import landing_content
from .form_input import form_email, form_fields

log = logging.getLogger(__name__)
bp = Blueprint("main", __name__)
TOPICS = {"Idea", "Bug", "Question", "Other"}


@bp.get("/")
def index():
    return render_template("index.html", **landing_content)


def form_error(code, status):
    return jsonify(ok=False, error=code), status


@bp.errorhandler(RequestEntityTooLarge)
def form_too_large(_error):
    return form_error("too_large", 413)


def allow_form(kind, value, limit):
    throttle = current_app.extensions["marketing_form_throttle"]
    return throttle.allow(request.endpoint, kind, value, limit)


def member_state(body):
    return body.get("status") if isinstance(body, dict) else None


def finish_opt_in(email, status, body):
    """Only an explicit new submission can re-invite an unsubscribed member."""
    state = member_state(body) if 200 <= status < 300 else None
    member_exists = isinstance(body, dict) and body.get("title") == "Member Exists"
    if (200 <= status < 300 and state is None) or (status == 400 and member_exists):
        lookup, member = mc_get_member(email)
        if not 200 <= lookup < 300:
            log.warning("Subscription member lookup unavailable")
            return
        state = member_state(member)
    if state == "unsubscribed":
        patched, _ = mc_patch_status(email, "pending")
        if not 200 <= patched < 300:
            log.warning("Subscription re-invite unavailable")
    # Pending/subscribed contacts need no extra send. Cleaned/archived contacts
    # are not reactivated. None of these states are reported to the requester.


@bp.post("/subscribe")
def subscribe():
    if not allow_form("peer", request.remote_addr or "unknown", 60):
        return form_error("try_later", 429)
    try:
        data = form_fields()
        if data.get("company", "").strip():
            return form_error("invalid_input", 400)
        email = form_email(data.get("email") or data.get("EMAIL", ""))
    except ValueError:
        return form_error("invalid_input", 400)

    if not mc_has_config():
        return form_error("unavailable", 503)
    if not allow_form("email", email, 1):
        return jsonify(ok=True)
    try:
        status, body = mc_upsert_pending(email, tags=["OppVest-Site"])
        if status in (401, 403, 429) or not 200 <= status < 500:
            log.warning("Subscription provider unavailable")
            return form_error("unavailable", 503)
    except (RequestException, ValueError):
        log.warning("Subscription provider unavailable")
        return form_error("unavailable", 503)

    # A follow-up call is state-dependent: never expose its outcome or raw body.
    try:
        finish_opt_in(email, status, body)
    except (RequestException, ValueError):
        log.warning("Subscription follow-up unavailable")
    return jsonify(ok=True)


@bp.post("/feedback")
def feedback():
    if not allow_form("peer", request.remote_addr or "unknown", 30):
        return form_error("try_later", 429)
    try:
        data = form_fields()
        if data.get("company", "").strip():
            return form_error("invalid_input", 400)
        email = form_email(data.get("email", ""))
        name = data.get("name", "").strip()
        topic = data.get("topic", "").strip() or "Other"
        message = data.get("message", "").strip()
        if len(name) > 100 or topic not in TOPICS or not 10 <= len(message) <= 1000:
            return form_error("invalid_input", 400)
    except ValueError:
        return form_error("invalid_input", 400)

    if not allow_form("email", email, 1):
        return form_error("try_later", 429)
    text = f"Name: {name or 'Anonymous'}\nTopic: {topic}\n\n{message}"
    html = f"<pre style=\"white-space: pre-wrap\">{escape(text)}</pre>"
    try:
        status, body = rs_send_feedback_email(f"[OppVest] Feedback - {topic}", html, text, reply_to=email)
        if 200 <= status < 300 and isinstance(body, dict) and body.get("id"):
            return jsonify(ok=True)
    except (RequestException, ValueError):
        pass
    log.warning("Feedback provider unavailable")
    return form_error("unavailable", 503)


@bp.get("/api/kpi")
def api_kpi():
    return jsonify({"ok": True, "data": aggregate_kpi()})
