# Contributing to OppVest

Start with [README](../README.md) and the [roadmap](../docs/roadmap.md). Use
`codex/DEV-###-description` feature branches and a single reviewable PR per sprint.
Check the tracker and recent PRs before assigning a new DEV number.

Run `docker compose build` and `docker compose run --rm tests`. Use fake providers
for all development and automated tests. Document commands actually run and any
checks that remain blocked. Keep formatting changes separate from behavior changes.

A PR should explain the problem, resulting behavior, validation, cost impact,
rollout/rollback implications, and remaining owner decisions. Do not include tokens
or raw provider responses containing personal information.

The owner reviews and merges at their own pace. If any repository PR is open at
Friday preflight, the Project Manager reports it and stops without delegating work.
Do not automatically assign review revisions, start dependent work, or stack PRs.
Production release is a separate owner
action. The existing push-to-master auto-deployment must be disabled before the
first merge. Do not upgrade GitHub to enable branch protections without approval.
