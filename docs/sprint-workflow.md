# Friday Project Manager → Engineer workflow

## Schedule and activation record

- **Name:** OppVest Project Manager.
- **Automation ID:** `oppvest-project-manager`, created in the app with status PAUSED.
- **Schedule:** Fridays at 08:00 America/Denver; retain 08:00 through daylight-saving changes.
- **Execution:** standalone local scheduled action bound to the OppVest project. Each
  occurrence starts a fresh Project Manager session, with one Engineer subagent only
  after readiness passes. Use the app's automation controls, never a shell cron job
  or an API-billed runner. The computer, Docker and desktop app must be running.
- **Activation:** create paused until all preflight capabilities below are verified.
  As of November 23, 2026, ChatGPT sign-in and delegation in the interactive session
  are confirmed. Scheduled-session delegation, reliable five-hour/weekly quota
  visibility, no-paid-fallback settings and unattended permissions remain unverified.
  A live scheduled dry run must confirm these; do not infer them from interactive access.
  Computer Use cannot access the Codex app's settings, so quota/billing verification
  needs owner-visible account settings or a supported runtime status source. No
  inaccessible setting is treated as verified and the action remains paused.
- **Bootstrap:** these instructions first ship in PR #19. While it is open, the
  manager can perform read-only operational checks and report it, but may not spawn
  an Engineer. After merge, always read these documents at the latest remote master SHA.

## Shared budget

| Activity | Maximum planned minutes |
| --- | ---: |
| Project Manager readiness and assignment | 20 |
| Engineer implementation | 120 |
| Engineer local Docker tests | 60 |
| Engineer diff review, commit, push and PR | 25 |
| Project Manager independent verification and handoff | 15 |
| Total across both agents | 240 |
| Unused portion of the five-hour window | 60 |

Finish by noon America/Denver or the quota reserve threshold, whichever is earlier.
Missed/delayed starts do not extend noon. After noon, report a missed window and stop.
Finish early when complete; never add scope to fill the budget. Both agents consume
one shared allowance. Check fresh five-hour and weekly remaining capacity before
assignment and at work boundaries; begin wrapping up before the 20% reserve.
If measurements are unavailable/stale, stop rather than estimate from elapsed time.
A four-hour budget is not a platform-enforced 80% usage cap. Never buy credits,
upgrade, use an API key, or switch services to continue. Existing approved subscriptions
may continue; no new/increased charge or paid usage is authorized.

## Project Manager operating procedure

### 1. Acquire exclusive local run ownership

Before work, atomically create `/private/tmp/oppvest-friday-sprint.lock` and record
this run's identifier and start time without secrets. This single lock covers every
OppVest worktree and the full parent/child session. If it already exists, report an
active or stale lock and stop; do not remove another run's lock. Permission failure
also blocks the run. Release only the current run's lock during final cleanup,
after its Engineer has stopped. If the process crashes, a human must inspect and
clear the stale lock before resuming. The lock is local, matching the local schedule.

### 2. Inspect DigitalOcean and HTTPS read-only

Inspect OppVest App Platform app `b50f0992-a31b-453f-8f67-e2c4dea009a7`, its active
phase, deployed service SHA, latest ten deployment records and configured/active
alerts. Print only an allowlisted operational summary; do not print environment
values, raw deployment specs, customer data or secrets. Check https://oppvest.app/
with normal TLS verification. Once deployed, also check `/healthz` and `/dashboard`.
A pre-MVP `/healthz` 404 is expected only when the deployed revision lacks that route;
a root failure, TLS error, failed active deployment, or failing existing health route
is an issue. Missing read access means unknown health and blocks development.

A historical failed deployment superseded by a later healthy active deployment is
informational. A newer failed/error deployment, active error alert or unresolved
availability problem is a blocker. A merged master ahead of production is expected
with manual releases; record both SHAs and do not deploy to align them. The current
push-to-master deployment setting is an unresolved release-gate finding until the
owner/release agent disables and verifies it. Report deployment issues and stop
without assigning a repair sprint or mutating production.

### 3. Inspect GitHub and reconcile the roadmap

Query `BocanStudio/OppVest` for **all** open PRs, including drafts. Any open PR means
report its links and stop, even if it has review requests. Never auto-merge, auto-close,
assign revisions or start independent work while a PR is open. No polling while
waiting for the owner. Still report this inventory if the deployment check found issues.

Resolve the latest remote `master` SHA. Read AGENTS.md, docs/roadmap.md and this
workflow at that SHA through authenticated GitHub reads or a clean managed checkout;
never reset/stash/modify the owner's dirty checkout. Missing authoritative documents
or conflicting instructions block delegation. Use the current tracker and merged PR
readbacks (repository, base, merge state, merge commit and changed files) to reconcile
each sprint. A claimed Complete state needs verified merge evidence. Closed/unmerged
PRs are incomplete. Record reconciliations in the next sprint PR rather than making
a direct push to master or creating a documentation-only extra PR during preflight.

### 4. Confirm readiness and select one sprint

Require fresh quota visibility, weekly capacity, included-subscription authentication,
confirmed no paid fallback, working Docker, required read/write permissions, clean
isolated-worktree support and available subagent tools. If any is unavailable, report
and stop without delegation. A successful ChatGPT login alone does not prove quota
availability or paid-fallback settings. Do not expand permissions or buy services to
pass readiness. Confirm no overlapping run and recheck all open PRs just before spawning.

Choose the earliest incomplete roadmap sprint whose dependencies are verified Complete
and whose owner decisions are satisfied. Preserve the roadmap's order. Resolve Ready
or Blocked state only from actual evidence, not a presumed owner decision. If nothing
is ready, report either MVP completion or the exact dependency/decision and stop.
The manager may reduce a ticket to its defined demonstrable slice; it may not invent
features, substitute providers, change architecture or reorder priorities unilaterally.

### 5. Spawn exactly one Engineer

Use the available subagent tools; this is explicit authorization for one Engineer
subagent per eligible run. Do not create another user-owned chat or another schedule.
Pass a self-contained assignment containing:

- repository, latest master base SHA, sprint identifier and state;
- exact roadmap tasks, features, acceptance checks and satisfied dependencies;
- approved scope, unresolved exclusions and relevant repository instructions;
- isolated checkout requirement, codex/ branch convention, PR base `master`;
- start/deadline, remaining time and shared quota reserve;
- local Docker/fake-provider commands, no live test email, no secrets;
- no merges/deployments/Terraform apply/cloud changes/vendor commitments or new spend;
- required result: PR URL, full head SHA, changed behavior, actual test commands/results,
  acceptance evidence, cost impact and any incomplete work/owner decisions.

Wait for the Engineer and monitor progress with bounded waits, checking the shared
budget at boundaries. Do not spawn additional agents or continue another sprint.
If the deadline/reserve arrives, tell the Engineer to wrap up and stop; preserve
partial work with a draft PR when feasible. Missing delegation support is a reported
blocker, not permission to fall back to an external API or paid service.

### 6. Verify the PR independently and finish

Read the PR back from GitHub rather than trusting the Engineer's statement. Require
correct repository, `OPEN` state, base `master`, assigned branch and exact full head
SHA. Inspect the changed files and PR body for sprint scope, actual test output and
acceptance evidence at that SHA. No hosted CI is required or enabled. Missing/failed
tests, missing evidence or an absent PR is an incomplete result; do not claim success.
Incomplete work must remain a draft PR, and a draft is not a successful ready handoff.
Use the same Engineer for a bounded correction only if time/quota remain; never
launch a second implementation session to finish after the window.

Report the operational check summary, selected sprint, PR link/head SHA, actual tests,
known limitations, remaining owner decisions and next eligible sprint. End the session
and leave it available in Scheduled for owner review. Do not merge, deploy, poll for
review, automatically archive the session, or start the next sprint. Stop any child
work before releasing this run's lock. Clean up only containers started by this run.

## Engineer operating procedure

Read the supplied assignment and authoritative repository instructions. Reuse a suitable
clean managed checkout or create an isolated worktree based on the assigned master SHA.
Preserve owner edits and secrets. Use one codex/ feature branch and implement only the
assigned tasks. Run relevant regression/acceptance checks locally in Docker with fake
providers; never send live email or subscriptions. Inspect touched UI as appropriate.
Keep time and quota within the manager's remaining shared budget.

Update the roadmap with verified predecessor merges and the current sprint's results;
set current work to Awaiting review, not Complete. Commit, push and open one PR to
master with problem/result, tasks completed, actual commands and test results,
acceptance evidence, cost impact, rollout/rollback implications and owner decisions.
No test result may be copied from an earlier commit without explaining applicability.
Use a draft for incomplete work. Return the full result listed in the assignment,
then stop. Neither role can authorize a release or new/increased vendor charge.

## Offline verification and capability boundaries

`dev/sprint_workflow.py` contains pure decisions for readiness, merge reconciliation,
sprint selection and PR verification. It does not call vendors, read account quota,
spawn agents, hold the run lock or enforce a timer. The manager gathers current,
sanitized evidence and performs those tool actions. Treat unavailable evidence as unknown.

Run the controlled scenarios without network:

```sh
python3 -m unittest discover -s tests -p test_sprint_workflow.py -v
docker compose build
docker compose run --rm tests
```

Check healthy/ready selection, each unknown/failed preflight, open PRs, overlapping
runs, closed/unmerged versus verified merged work, no-ready/completed roadmap,
wrong/missing PR identity or SHA, draft PRs and absent/failed test evidence. Passing
these mocks does not prove scheduled-session permissions, quota access or deployment
health. The live initial readback confirms PR #19 is open; an enabled run would
report that PR and stop without delegation. Validate the first scheduled execution
under the actual runtime before removing activation blockers.

References: [local scheduled tasks](https://learn.chatgpt.com/docs/automations?surface=app).
