# Friday sprint workflow

## Activation status

Not activated. Before scheduling, validate included-subscription authentication,
reliable remaining five-hour and weekly quota, local Docker and network permissions,
and absence of paid-credit/API fallback. This repository cannot verify account
billing or enforce Codex usage limits. If quota visibility is unavailable, request
a manual preflight rather than starting unattended development.

Use the Codex app's automation controls after these checks, not a shell cron job or
API-billed runner. Schedule Fridays at **08:00 America/Denver**, maintaining local
time through daylight-saving changes. The first possible date is November 27, 2026.
Keep the computer on, Docker available, and the app running. Do not create a duplicate
automation if one already exists. No automatic deployment is part of this schedule.

## Budget

| Activity | Maximum planned minutes |
| --- | ---: |
| Review roadmap, GitHub, decisions, costs and quota | 20 |
| Implementation | 120 |
| Docker and touched-UI checks | 60 |
| Diff review, roadmap, commit, push and PR | 40 |
| Total | 240 |
| Unused portion of the five-hour window | 60 |

Finish as soon as the ticket is complete. Begin wrapping up before the quota
reserve and stop by noon local time or the reserve threshold, whichever comes first.
Reserve at least 20% of the five-hour allowance, and check weekly capacity. Usage is
not proportional to elapsed time; a four-hour session does not imply 80% usage.
These are operating instructions, not a hard platform-enforced spending cap.

## Recurring action instructions

Work on OppVest's next ready development sprint. Read AGENTS.md, docs/roadmap.md,
this workflow, owner decisions, Git status, remote master, issues and PRs first.
Verify the quota and billing preflight above. If credentials, Docker, permissions,
or quota are unavailable, report the blocker and stop; do not buy anything, use an
API key, purchase credits, or work around limits with another service.

Only one sprint PR may be open. If it has actionable review feedback, address it
on its branch. If it awaits owner review, report that and stop. Never create stacked
or dependent PRs. Select the earliest ready roadmap ticket after its predecessor
is merged, and confirm a testable slice fits the budget. Split excess scope before
starting; never use the buffer to add features.

Use a codex/ feature branch and a suitable isolated checkout when owner changes
exist. Preserve uncommitted work. Develop and test with local Docker, fake
providers, and no production secrets. Never send live test subscriptions or email.
Run the documented regression checks and inspect the touched flow as appropriate.

Keep infrastructure and production read-only. Do not merge, deploy, apply Terraform,
alter cloud settings, provision resources, accept commitments, or introduce paid
usage. Existing approved subscriptions may continue; any new/increased charge
requires a concrete owner cost decision described in the roadmap.

Update the roadmap with progress and verification, commit, push the feature branch,
and submit one PR. Include changed behavior, actual checks, cost impact, any relevant
screenshots, rollback implications, remaining decisions and the next ready ticket.
An unfinished slice gets a draft PR and a precise carry-forward note. Leave review,
approval, merge and DigitalOcean release to the owner and their separate review agent.

## DEV-016 manual demonstration

From a clean checkout of the sprint branch, without a .env file:

```sh
docker compose build
docker compose up -d --wait site
docker compose run --rm tests
curl -i http://localhost:5001/
curl http://localhost:5001/api/kpi
docker compose down
```

Inspect the homepage in a browser. POST forms only to localhost using sample
addresses ending in `.invalid`. No email is sent. Outage coverage is part of the
offline regression suite. Production behavior and production configuration are
unchanged; known form/security fixes remain in DEV-018.
