import os
import time
import requests
from typing import Any, Dict, Optional
from datetime import datetime, timedelta

_CACHE: Dict[str, Any] = {}
_TTL = 60  # seconds


def _get(key: str) -> Optional[Any]:
    v = _CACHE.get(key)
    return v[0] if v and (time.time() - v[1] < _TTL) else None


def _set(key: str, data: Any) -> None:
    _CACHE[key] = (data, time.time())


def mailchimp_kpi() -> Dict[str, Any]:
    c = _get("mc")
    if c:
        return c
    dc = os.getenv("MAILCHIMP_SERVER_PREFIX")
    key = os.getenv("MAILCHIMP_API_KEY")
    list_id = os.getenv("MAILCHIMP_LIST_ID")
    auth = ("anything", key)
    base = f"https://{dc}.api.mailchimp.com/3.0"

    r1 = requests.get(f"{base}/lists/{list_id}", auth=auth, timeout=8)
    r1.raise_for_status()
    stats = r1.json().get("stats", {})
    r2 = requests.get(f"{base}/lists/{list_id}/members",
                      params={"status": "pending", "count": 1}, auth=auth, timeout=8)
    r2.raise_for_status()
    out = {
        "mc_subscribed": stats.get("member_count", 0),
        "mc_unsubscribed": stats.get("unsubscribe_count", 0),
        "mc_pending": r2.json().get("total_items", 0),
    }
    _set("mc", out)
    return out


def resend_kpi() -> Dict[str, Any]:
    c = _get("resend")
    if c:
        return c

    api = os.getenv("RESEND_API_KEY")
    if not api:
        return {
            "resend_30d_sent": None,
            "resend_total_sent": None,
        }

    r = requests.get(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {api}"},
        params={"limit": 100},
        timeout=8,
    )

    if r.status_code != 200:
        return {"resend_error": f"HTTP {r.status_code}: {r.text}"}

    data = r.json()
    items = data.get("data") or data.get("items") or []

    now = datetime.utcnow()
    sent_30d = 0
    total_sent = len(items)

    for m in items:
        ts = m.get("created_at") or m.get("date")
        status = (m.get("status") or "").lower()
        if not ts or status not in ("sent", "delivered"):
            continue

        try:
            t = datetime.fromisoformat(
                ts.replace("Z", "").replace("+00:00", ""))
            if (now - t) <= timedelta(days=30):
                sent_30d += 1
        except Exception:
            pass

    out = {
        "resend_30d_sent": sent_30d,
        "resend_total_sent": total_sent,
    }

    _set("resend", out)
    return out


def github_kpi() -> Dict[str, Any]:
    c = _get("gh")
    if c:
        return c

    owner = os.getenv("GITHUB_OWNER")
    repo = os.getenv("GITHUB_REPO")
    tok = os.getenv("GITHUB_TOKEN")

    if not (owner and repo and tok):
        return {
            "gh_last_release": None,
            "gh_last_commit": None,
            "gh_open_prs": None,
            "gh_open_issues": None,
        }

    h = {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json"
    }
    base = f"https://api.github.com/repos/{owner}/{repo}"

    lr = requests.get(f"{base}/releases/latest", headers=h, timeout=8)
    last_release = lr.json().get("tag_name") if lr.status_code == 200 else None

    meta = requests.get(base, headers=h, timeout=8)
    default_branch = None
    if meta.status_code == 200:
        default_branch = meta.json().get("default_branch") or "main"
    else:
        default_branch = "main"

    cr = requests.get(f"{base}/commits/{default_branch}", headers=h, timeout=8)
    last_commit = None
    if cr.status_code == 200:
        j = cr.json()
        last_commit = {
            "sha": (j.get("sha") or "")[:7],
            "author": j.get("commit", {}).get("author", {}).get("name"),
            "date": j.get("commit", {}).get("author", {}).get("date"),
        }

    prs = requests.get(f"{base}/pulls", headers=h,
                       params={"state": "open", "per_page": 100}, timeout=8)
    issues = requests.get(f"{base}/issues", headers=h,
                          params={"state": "open", "per_page": 100}, timeout=8)
    out = {
        "gh_last_release": last_release,
        "gh_last_commit": last_commit,
        "gh_open_prs": len(prs.json()) if prs.status_code == 200 else None,
        "gh_open_issues": len([i for i in issues.json() if "pull_request" not in i]) if issues.status_code == 200 else None,
    }
    _set("gh", out)
    return out


def digitalocean_kpi() -> Dict[str, Any]:
    c = _get("do")
    if c:
        return c

    tok = os.getenv("DO_API_TOKEN")
    app_id = os.getenv("DO_APP_ID")
    if not (tok and app_id):
        out = {"do_status": None, "do_when": None, "do_ok": None}
        _set("do", out)
        return out
    h = {"Authorization": f"Bearer {tok}"}

    r = requests.get(
        f"https://api.digitalocean.com/v2/apps/{app_id}/deployments",
        headers=h,
        params={"per_page": 1},
        timeout=10
    )

    if r.status_code != 200:
        out = {"do_status": None, "do_when": None,
               "do_ok": None, "do_error": r.text}
        _set("do", out)
        return out

    data = r.json() or {}
    items = data.get("deployments") or data.get(
        "items") or data.get("data") or []
    dep = items[0] if items else {}

    status = (
        dep.get("phase")
        or dep.get("state")
        or (dep.get("status") or {}).get("state")
        or "unknown"
    )

    when = dep.get("created_at") or dep.get(
        "updated_at") or dep.get("deployed_at")
    status_l = str(status).lower()
    ok = status_l in ("active", "success", "succeeded", "running", "completed")

    out = {"do_status": status, "do_when": when, "do_ok": bool(ok)}
    _set("do", out)
    return out


def aggregate_kpi() -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    try:
        out.update(mailchimp_kpi())
    except Exception as e:
        out["mc_error"] = str(e)

    try:
        out.update(resend_kpi())
    except Exception as e:
        out["resend_error"] = str(e)

    try:
        out.update(github_kpi())
    except Exception as e:
        out["gh_error"] = str(e)

    try:
        out.update(digitalocean_kpi())
    except Exception as e:
        out["do_error"] = str(e)

    return out
