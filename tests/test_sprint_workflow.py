"""Controlled manager/Engineer scenarios without live vendors or delegation."""

from copy import deepcopy
import unittest

from dev.sprint_workflow import plan_run, reconcile_sprints, verify_engineer_pr


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.context = dict(deployment_ok=True, access_ok=True, quota_ok=True,
                            included_auth=True, no_paid_fallback=True,
                            delegation_available=True, overlapping_run=False,
                            open_prs=[])
        self.sprints = [
            {"id": "DEV-016", "status": "Awaiting review", "dependencies": [],
             "owner_gates_satisfied": True,
             "pr": {"state": "MERGED", "merge_verified": True}},
            {"id": "DEV-017", "status": "Queued", "dependencies": ["DEV-016"],
             "owner_gates_satisfied": True},
        ]
        self.expected = dict(repository="BocanStudio/OppVest", base="master",
                             branch="codex/DEV-017-dashboard", head="a" * 40)
        self.pr = dict(self.expected, state="OPEN", is_draft=False,
                       tests_passed=True, url="https://github.com/BocanStudio/OppVest/pull/20",
                       test_evidence="docker compose run --rm tests: 13 passed",
                       acceptance_evidence="All fixture panel states demonstrated")

    def test_healthy_run_selects_one_sprint_after_verified_merge(self):
        before = deepcopy(self.sprints)
        result = plan_run(self.context, self.sprints)
        self.assertEqual(result["action"], "delegate")
        self.assertEqual(result["sprint_id"], "DEV-017")
        self.assertEqual(result["sprints"][0]["status"], "Complete")
        self.assertEqual(self.sprints, before)

    def test_each_unconfirmed_preflight_blocks_delegation(self):
        for key in ("deployment_ok", "access_ok", "quota_ok", "included_auth",
                    "no_paid_fallback", "delegation_available"):
            for value in (False, None, "true"):
                with self.subTest(key=key, value=value):
                    result = plan_run(dict(self.context, **{key: value}), self.sprints)
                    self.assertEqual(result["action"], "stop")
                    self.assertIsNone(result["sprint_id"])

    def test_open_pr_stops_even_when_other_sprint_is_ready(self):
        result = plan_run(dict(self.context, open_prs=[{"number": 19}]), self.sprints)
        self.assertEqual(result["action"], "stop")
        self.assertIn("repository has open PRs", result["reasons"])

    def test_missing_pr_inventory_stops(self):
        result = plan_run(dict(self.context, open_prs=None), self.sprints)
        self.assertEqual(result["action"], "stop")

    def test_overlapping_or_unknown_run_stops(self):
        for value in (True, None):
            self.assertEqual(plan_run(dict(self.context, overlapping_run=value),
                                      self.sprints)["action"], "stop")

    def test_closed_unmerged_is_not_complete_and_can_be_retried(self):
        self.sprints[0]["pr"] = {"state": "CLOSED", "merge_verified": False}
        result = plan_run(self.context, self.sprints)
        self.assertEqual(result["sprint_id"], "DEV-016")
        self.assertEqual(result["sprints"][1]["status"], "Queued")

    def test_complete_without_verified_merge_is_blocked(self):
        self.sprints[0]["status"] = "Complete"
        self.sprints[0]["pr"] = {"state": "MERGED", "merge_verified": False}
        result = plan_run(self.context, self.sprints)
        self.assertEqual(result["action"], "stop")
        self.assertEqual(result["sprints"][0]["status"], "Blocked")

    def test_owner_gate_blocks_ready_selection(self):
        self.sprints[1]["owner_gates_satisfied"] = False
        self.assertEqual(plan_run(self.context, self.sprints)["action"], "stop")

    def test_finished_roadmap_stops(self):
        self.assertEqual(plan_run(self.context, self.sprints[:1])["action"], "stop")

    def test_reconciliation_never_mutates_input(self):
        before = deepcopy(self.sprints)
        reconcile_sprints(self.sprints)
        self.assertEqual(self.sprints, before)

    def test_matching_open_pr_with_passing_evidence_is_verified(self):
        self.assertEqual(verify_engineer_pr(self.pr, self.expected),
                         {"verified": True, "draft_required": False, "reasons": []})

    def test_wrong_identity_or_commit_is_incomplete(self):
        for field in self.expected:
            with self.subTest(field=field):
                result = verify_engineer_pr(dict(self.pr, **{field: "wrong"}), self.expected)
                self.assertFalse(result["verified"])
                self.assertTrue(result["draft_required"])

    def test_failed_missing_or_draft_pr_is_incomplete(self):
        cases = [None, {}, dict(self.pr, state="CLOSED"), dict(self.pr, is_draft=True),
                 dict(self.pr, tests_passed=False), dict(self.pr, test_evidence=" "),
                 dict(self.pr, acceptance_evidence=""), dict(self.pr, url=None)]
        for actual in cases:
            with self.subTest(actual=actual):
                result = verify_engineer_pr(actual, self.expected)
                self.assertFalse(result["verified"])
                self.assertTrue(result["draft_required"])

    def test_non_master_assignment_is_rejected(self):
        expected = dict(self.expected, base="other")
        result = verify_engineer_pr(dict(self.pr, base="other"), expected)
        self.assertFalse(result["verified"])

    def test_matching_wrong_repository_assignment_is_rejected(self):
        expected = dict(self.expected, repository="other/repository")
        self.assertFalse(verify_engineer_pr(dict(self.pr, **expected), expected)["verified"])

    def test_matching_non_feature_branch_is_rejected(self):
        expected = dict(self.expected, branch="master")
        self.assertFalse(verify_engineer_pr(dict(self.pr, **expected), expected)["verified"])

    def test_abbreviated_assignment_commit_is_rejected(self):
        expected = dict(self.expected, head="abc123")
        self.assertFalse(verify_engineer_pr(dict(self.pr, **expected), expected)["verified"])


if __name__ == "__main__":
    unittest.main()
