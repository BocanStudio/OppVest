# pylint: disable=missing-module-docstring, missing-function-docstring, line-too-long, too-many-branches, too-many-return-statements, fixme

import os
import json
import hashlib
import logging
import requests

log = logging.getLogger(__name__)

API_KEY = os.getenv("MAILCHIMP_API_KEY")
DC = os.getenv("MAILCHIMP_SERVER_PREFIX")
LIST_ID = os.getenv("MAILCHIMP_LIST_ID")
AUTH = ("anystring", API_KEY) if API_KEY else None
BASE = f"https://{DC}.api.mailchimp.com/3.0" if DC else None


def mc_has_config():
    return bool(API_KEY and DC and LIST_ID and AUTH and BASE)


def _hash(email: str) -> str:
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
