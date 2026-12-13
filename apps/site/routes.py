# pylint: disable=missing-module-docstring, missing-function-docstring, line-too-long, too-many-branches, too-many-return-statements, fixme
# TODO: reduce branching in /subscribe by extracting state handlers

import logging

from flask import Blueprint, render_template, request, jsonify

from oppvest.services.mailchimp import (
    mc_has_config,
    mc_upsert_pending,
    mc_get_member,
    mc_resend_confirmation,
    mc_patch_status,
)

from oppvest.services.resend import rs_send_feedback_email
from oppvest.services.kpi import aggregate_kpi

from .content.landing import landing_content

log = logging.getLogger(__name__)

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    # The landing page copy is kept in the content module.
    return render_template("index.html", **landing_content)


@bp.post("/subscribe")
def subscribe():

    data = request.get_json(silent=True) or {}

    email = (
        request.form.get("email")
        or request.form.get("EMAIL")
        or data.get("email")
        or ""
    )
    email = email.strip().lower()

    if not email:
        return jsonify({"ok": False, "error": "missing_email"}), 400

    if not mc_has_config():
        return jsonify({"ok": False, "error": "server_misconfigured"}), 500

    # try idempotent upsert to 'pending'
    status, body = mc_upsert_pending(email, tags=["OppVest-Site"])

    log.debug("[MC] Upsert Status: %s: %s", status,
              body if status >= 400 else "{ok}")

    if 200 <= status < 300:

        mc_state = (body or {}).get("status")

        log.debug("[MC] State After Upsert: %s", mc_state)

        if mc_state == "pending":
            return jsonify({"ok": True, "info": "pending_or_updated"}), 200

        if mc_state == "subscribed":
            return jsonify({"ok": True, "info": "already_subscribed"}), 200

        if mc_state == "unsubscribed":

            # change state to pending to restart opt-in
            ps, pb = mc_patch_status(email, "pending")

            log.debug("[MC] Patch->Pending Status:%s", ps)

            if 200 <= ps < 300:
                return jsonify({"ok": True, "info": "reinvited"}), 200
            return jsonify({"ok": False, "error": "retry_failed", "detail": pb}), 400

        if mc_state in ("cleaned", "archived"):
            return jsonify({"ok": False, "error": f"member_{mc_state}", "detail": "Cannot send confirmation to this address."}), 400

        # if body does not include status, GET status
        m_status, member = mc_get_member(email)
        mc_state = (member or {}).get("status")

        log.debug("[MC] 2xx Status: %s: %s", m_status, mc_state)

        if mc_state == "pending":
            return jsonify({"ok": True, "info": "pending_or_updated"}), 200

        if mc_state == "subscribed":
            return jsonify({"ok":
                            True, "info": "already_subscribed"}), 200

        if mc_state == "unsubscribed":
            ps, pb = mc_patch_status(email, "pending")

            log.debug("[MC] Patch->Pending Status: %s: %s", ps, pb)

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

        log.debug("[MC] GET Status: %s: %s", m_status, state)

        if state == "pending":

            # resend confirmation email (may be throttled)
            rs, rb = mc_resend_confirmation(email)

            log.debug("[MC] Resend Status: %s: %s",
                      rs, rb if rs >= 400 else "{ok}")

            if 200 <= rs < 300:
                return jsonify({"ok": True, "info": "resent"}), 200

            # if throttled, still treat as okay and send helpful message
            return jsonify({"ok": True, "info": "already_pending"}), 200

        if state == "subscribed":
            return jsonify({"ok": True, "info": "already_subscribed"}), 200

        if state == "unsubscribed":

            # change state to pending to restart opt-in
            ps, pb = mc_patch_status(email, "pending")

            log.debug("[MC] Patch->Pending Status: %s: %s",
                      ps, pb if ps >= 400 else "{ok}")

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
        log.error("[RS] Input Error: Bot Detected")
        return jsonify({"ok": False, "error": "bot_detected"}), 400
    if not email or not message:
        log.error("[RS] Input Error: Missing Required Fields")
        return jsonify({"ok": False, "error": "missing_fields"}), 400
    if len(message) < 10 or len(message) > 1000:
        log.error("[RS] Input Error: Invalid Length")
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

    status, body = rs_send_feedback_email(subject, html, text, reply_to=email)

    if status == 200 and isinstance(body, dict) and body.get("id"):
        log.debug("[RS] Request Succeeded: %s: %s", status, body)
        return jsonify({"ok": True}), 200

    log.error("[RS] Request Failed: %s: %s", status, body)
    return jsonify({"ok": False, "error": "send_failed", "detail": body}), 500


@bp.get("/api/kpi")
def api_kpi():
    return jsonify({"ok": True, "data": aggregate_kpi()})
