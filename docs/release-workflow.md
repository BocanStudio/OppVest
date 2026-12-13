# Saturday DevOps review and release

## Schedule and authority

**OppVest DevOps Engineer** runs Saturdays at **08:00 America/Denver** as a standalone
local scheduled session. It supervises one release candidate in BocanStudio/OppVest,
sequential Senior Engineer and Security Engineer reviews, owner acceptance, and an
approved DigitalOcean release or verified rollback. Keep the computer, Codex and
Docker running. This schedule does not enable or change the paused Friday manager.
The app automation ID is `oppvest-devops-engineer`; it was created ACTIVE on
November 23, 2026. First scheduled Saturday: November 28, 2026.

The schedule is active for review. Each run checks supported tool availability,
ChatGPT/included authentication, fresh quota with the 20% reserve and weekly capacity,
permissions and the shared local lock before delegation. Use `get_usage_limits` when
available; unknown values block work. Never buy credits, invoke resets, use API-billed
fallback or expand permissions to continue. A run that cannot review reports why.
Both reviewers and DevOps share at most four hours; reserve the final hour of a
five-hour window. Finish the Saturday review phase by noon. A later owner-approved
release is a resumed phase with a fresh quota/deadline check, not permission to exceed
the original allowance. Reserve time/quota for recovery before mutating production.

## 1. Select and freeze a review candidate

Acquire the same exclusive `/private/tmp/oppvest-friday-sprint.lock` used by the
Friday manager; record this run's identity. Any existing/unknown/stale lock blocks
the run until a human resolves it. Release only this run's lock when all child work
ends. Never hold it indefinitely while waiting for the owner.

Read current repository instructions and this workflow at latest master. Bootstrap:
until this document merges via PR #19, the schedule's saved prompt supplies the
operating contract; do not claim these files already exist on master. Read GitHub
and DigitalOcean read-only. Select the single open non-draft PR targeting master.
If none exists, report no review candidate; if multiple exist, ask the owner to select
one and stop. Do not silently review or deploy a different PR. Draft work is not ready.
Capture PR URL/number, author, full head SHA, base SHA, diff, actual checks/test evidence
and current deployment ID/SHA/health. Preserve owner edits using a clean isolated
checkout. If a prior reviewed/approved PR is merged but its release is pending, resume
only from a verifiable prior release packet and owner acceptance; never deploy an
arbitrary newer master just because no PR is open.

## 2. Senior Engineer review

Spawn one Senior Engineer subagent with the frozen PR/head/base and a self-contained
read-only review assignment. It assesses quality, established conventions and standards,
logic, edge cases, regressions, dependency and migration compatibility, maintainability,
scope versus the roadmap and test coverage. Run relevant local Docker tests with fake
providers; inspect the prospective merge result when needed. Do not send live test
email, edit the branch, merge or deploy. Return PASS or BLOCKED, file/line findings,
severity, rationale, actual commands/results and any checks that could not run.
Do not confuse reported tests with tests actually reproduced at the reviewed commit.

## 3. Security Engineer review

After the Senior Engineer finishes, spawn one Security Engineer subagent for the SAME
head/base, including Senior findings. Run this review even if Senior found blockers,
provided quota/time remain, so the owner receives both reviews. Inspect tracked code,
configuration and relevant Git diff/history for committed secrets, tokens, credentials,
real `.env` values, sensitive logs/errors, input validation, escaping/injection,
authorization, CSRF where relevant, network/SSRF exposure, dependency risks, secret
handling and unsafe infrastructure/deployment changes. Reproduce relevant checks
locally, never probe/exploit production or upload private source to another vendor.

Environment variable NAMES and safe placeholder documentation are legitimate. Reject
exposed secret/sensitive values, credentials and tracked real `.env` files; do not
remove necessary runtime environment configuration. Redact findings: report path/line,
category and remediation, never print the secret. A scanner exit or absence of a match
is not proof that no vulnerability exists. Return PASS or BLOCKED, severity/evidence,
actual checks, limitations and required owner remediation (including credential rotation
when appropriate). Never buy a scanner/subscription or enable paid CI.

## 4. Owner review packet and acceptance

DevOps checks that both reports identify the frozen head/base and that neither changed
during review. Any code/base change invalidates the reports and requires new reviews.
Both reviews must PASS and required tests must pass before recommending release.
Security/logic blockers are reported, not automatically accepted, hidden or fixed.

Present a consolidated review packet in the DevOps run's chat and, as a redacted PR
comment, with both reports, tests, limitations, head/base, current healthy deployment,
exact release actions, resource/cost impact, rollback target and owner decisions.
Clearly state that automated reports do not guarantee bug-free or vulnerability-free
code. Do not submit a GitHub APPROVED review using the PR author's own account;
the connected owner and current PR author are both BocanOnline.

Ask the owner to reply in the DevOps run's chat:

`Approve merge and deploy PR #<number> at <full head SHA>`

The packet also binds the current base SHA and any specific proposed configuration
changes. This explicit user-authored acceptance authorizes that packet only, including
rollback to its named previous healthy deployment on failure. An automated verdict,
bot comment, unrelated PR comment or generic approval of another commit is insufficient.
After notifying the owner, END the turn/session in Awaiting owner acceptance. Leave it
available for the owner to resume; no polling, automatic archive or busy-wait. A new
Saturday session does not inherit approval from chat memory: it needs accessible,
verifiable original user acceptance and its packet, otherwise ask again.

## 5. Resume, merge and deploy only after acceptance

On owner acceptance in that session, reacquire the shared lock and recheck quota,
permissions, both reports, tests, PR head/base, active healthy deployment and the exact
cost/configuration diff. Changed head/base, expired evidence, unresolved findings,
missing rollback capability or an unhealthy baseline blocks the release and requires
new review/owner direction. Do not consume the reserve before completing recovery.

Preflight must establish existing-resource-only operation: no new services, databases,
workers, instance/region/count increases, paid features or vendor commitments. Any new
or increased charge requires a concrete separate owner cost approval before the action.
Deployment to the already approved existing service is the intended path; unknown cost
impact means stop. Retain production buildpacks; local Docker images are not release images.

Before merging, disable and verify auto-deploy-on-push using the EXACT minimal change
included in the owner-approved packet. Do not let a merge cause an uncontrolled release.
Preserve encrypted secret fields; never print a raw spec or rewrite unspecified config.
If Terraform/Ansible ownership has been adopted, use the reviewed repository runbooks
and approved plan; do not create drift through independent API spec edits. Before their
adoption, use the supported existing-service controls only; missing reproducible release
or rollback capability is a blocker, not permission to improvise infrastructure.

Merge the PR with expected-head protection, using a supported repository merge method
recorded in the packet. Verify the resulting master commit and prospective merge tree
match what was reviewed. Do not include concurrent unrelated master changes. Pin the
release source to that exact approved merged revision through the reviewed release
procedure; never blindly deploy whatever latest master becomes. Branch/ref/config
changes must already be named in the packet. Keep auto-deploy disabled.

Start one deployment to App Platform app `b50f0992-a31b-453f-8f67-e2c4dea009a7`.
Capture its ID and poll with bounded calls, at most 30 minutes for a normal deployment.
Confirm the active deployment's service source SHA equals the approved release commit,
all expected components are healthy, HTTPS `/` works, and `/healthz` and `/dashboard`
work if present in the deployed revision. Use provider-free smoke checks, never live
subscriptions or feedback delivery. Require three successful health samples 30 seconds
apart and inspect sanitized startup/error signals before marking success.

## 6. Failure and rollback

Before deployment, record a verified healthy deployment ID/SHA and confirm that rollback
is supported for it. DigitalOcean supports rollback to recent successful deployments,
subject to region/database compatibility; rollback restores code/config/spec but does
not restore database contents. Any destructive/irreversible migration requires its own
reviewed backup/recovery plan and explicit owner authorization before merge/deploy.

On build/deploy failure, wrong revision, unhealthy components or failed smoke checks,
retain the previous healthy deployment if it is still active; otherwise invoke the
supported rollback to the recorded healthy deployment. Verify returned deployment ID,
source SHA, healthy components and the same public smoke checks. Ensure rollback does
not re-enable auto-push or overwrite Terraform-managed configuration without the reviewed
recovery procedure. Never repeatedly rebuild the failing revision or delete resources.

Report one of: **Merged and deployed, verified healthy**; **Deployment failed, previous
healthy version retained/restored and verified**; or **Recovery failed/blocked, owner
intervention required**. Do not claim completion if recovery cannot be verified. Runtime
rollback does not unmerge GitHub; keep the failed merged commit identified for a later
reviewed fix/revert, never force-push master. Stop other release activity, preserve only
redacted evidence, notify the owner immediately and end with explicit next steps.

Reference: [DigitalOcean deployment and rollback behavior](https://docs.digitalocean.com/products/app-platform/how-to/manage-deployments/).
