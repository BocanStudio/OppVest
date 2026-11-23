"""Offline decisions for the Friday manager; no network calls or side effects.

Callers gather and sanitize evidence themselves. Booleans must be confirmed True
or False as specified; missing evidence never authorizes unattended engineering.
"""

from copy import deepcopy
import re


def reconcile_sprints(sprints):
    """Copy sprint records, accepting completion only with verified merge evidence.

    Records have id, status, dependencies, owner_gates_satisfied, and optional pr.
    A pr has state (OPEN/CLOSED/MERGED) and merge_verified (boolean).
    """
    result = deepcopy(sprints)
    for sprint in result:
        pr = sprint.get("pr") or {}
        if pr.get("state") == "MERGED" and pr.get("merge_verified") is True:
            sprint["status"] = "Complete"
        elif sprint.get("status") == "Complete":
            sprint["status"] = "Blocked"
        elif pr.get("state") == "CLOSED":
            sprint["status"] = "Queued"
    return result


def plan_run(context, sprints):
    """Choose one eligible sprint, or stop with reasons and reconciled records.

    Context confirms deployment_ok, access_ok, quota_ok, included_auth,
    no_paid_fallback, delegation_available; overlapping_run must be False and
    open_prs must be an empty list. quota_ok means reliable fresh five-hour and
    weekly capacity evidence, including the agreed reserve, was checked upstream.
    """
    records = reconcile_sprints(sprints)
    reasons = []
    for key in ("deployment_ok", "access_ok", "quota_ok", "included_auth",
                "no_paid_fallback", "delegation_available"):
        if context.get(key) is not True:
            reasons.append(f"{key} is not confirmed")
    if context.get("overlapping_run") is not False:
        reasons.append("no-overlap evidence is not confirmed")
    prs = context.get("open_prs")
    if not isinstance(prs, list):
        reasons.append("open PR inventory is unavailable")
    elif prs:
        reasons.append("repository has open PRs")
    complete = {s["id"] for s in records if s.get("status") == "Complete"}
    selected = None
    if not reasons:
        for sprint in records:
            if (sprint.get("status") in ("Queued", "Ready")
                    and sprint.get("owner_gates_satisfied") is True
                    and isinstance(sprint.get("dependencies"), list)
                    and set(sprint["dependencies"]) <= complete):
                selected = sprint["id"]
                sprint["status"] = "Ready"
                break
        if selected is None:
            reasons.append("no ready sprint; roadmap complete or owner/dependency gate remains")
    return {"action": "delegate" if selected else "stop", "sprint_id": selected,
            "reasons": reasons, "sprints": records}


def verify_engineer_pr(actual, expected):
    """Verify a sanitized GitHub PR readback against the Engineer assignment.

    Expected: repository, base, branch, head. Actual adds state, url, is_draft,
    tests_passed, test_evidence and acceptance_evidence. Verified means the PR is
    review-ready, never that its sprint is Complete (that requires a later merge).
    """
    if not actual:
        return {"verified": False, "draft_required": True,
                "reasons": ["PR readback is missing"]}
    reasons = []
    for field in ("repository", "base", "branch", "head"):
        value = expected.get(field)
        if not isinstance(value, str) or not value.strip() or actual.get(field) != value:
            reasons.append(f"PR {field} does not match assignment")
    if expected.get("base") != "master":
        reasons.append("assignment must target master")
    if expected.get("repository") != "BocanStudio/OppVest":
        reasons.append("assignment must target BocanStudio/OppVest")
    if not str(expected.get("branch", "")).startswith("codex/"):
        reasons.append("assignment must use a codex/ feature branch")
    if not re.fullmatch(r"[0-9a-f]{40}", str(expected.get("head", ""))):
        reasons.append("assignment must include the full commit SHA")
    if actual.get("state") != "OPEN":
        reasons.append("PR is not open")
    if actual.get("is_draft") is not False:
        reasons.append("PR is draft or draft status is unavailable")
    if actual.get("tests_passed") is not True:
        reasons.append("passing tests are not confirmed")
    for field in ("url", "test_evidence", "acceptance_evidence"):
        value = actual.get(field)
        if not isinstance(value, str) or not value.strip():
            reasons.append(f"PR {field} is missing")
    return {"verified": not reasons, "draft_required": bool(reasons), "reasons": reasons}
