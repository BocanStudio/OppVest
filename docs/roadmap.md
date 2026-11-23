# OppVest free MVP roadmap

Approved November 23, 2026. Goal: a public, read-only US dashboard at
`oppvest.app/dashboard` using the current single App Platform service. Testers pay
nothing. Accounts, payments, calculators, a separate API deployment, and a package
rename are outside MVP. The owner controls product priorities and production releases.

## Baseline and decisions

The audited local, remote, and deployed baseline is `62e8646` on private repository
`BocanStudio/OppVest`, branch `master`. Production currently deploys on pushes to
master; owner/release-agent removal of that setting is required before the first
merge. No branch protection, CI workflow, release, database, or droplet was found.
The current App Platform instance lists a $5/month base price. Billing was denied;
actual invoices, email plans, and overage exposure still require owner review.

DEV-016 deliberately incorporates the owner's requirements consolidation and moves
the empty root contribution guide into `.github/CONTRIBUTING.md`, adding workflow
instructions. The original dirty checkout is preserved. Development work runs in an
isolated checkout; untracked secrets and local environments are never copied.

## Sprint queue

Each row is one sprint, ticket, and PR, at most four hours including tests and PR
submission. Proceed in order only after the preceding PR is merged. Never add work
to fill the time budget. Record actual checks and PR links as each slice completes.

| Milestone | Ticket | Deliverable / acceptance | State |
| --- | --- | --- | --- |
| A: reproducible preview | DEV-016 | Docker, fake providers, setup docs, home/API/form smoke checks; clean-checkout reproduction | Awaiting owner review |
| A | DEV-017 | Observation contract, `/dashboard`, `/api/markets`, clearly labeled sample panels and empty/stale/unavailable states | Queued |
| B: safe operation | DEV-018 | Resend config call, plaintext message, escaped HTML, bounded input/throttling, sanitized errors, free-preview copy; mocked regression tests | Queued |
| B | DEV-019 | Terraform configuration, tool/provider pins, protected local state/import runbook; owner-run no-change import baseline | Queued |
| B | DEV-020 | Owner-run Ansible release/rollback, production release branch, SHA verification; mocked DO tests | Queued |
| C: three real markets | DEV-021 | Exact source qualification, terms, limits, sample responses, and freshness rules for all three sources | Queued |
| C | DEV-022 | BLS national seasonally adjusted unemployment, normalized and displayed with failure tests | Queued |
| C | DEV-023 | FHFA national purchase-only HPI and annual change, revisions/missing-period tests | Queued |
| C | DEV-024 | Federal Reserve quarterly public-equity market value, correct units and explanatory copy | Queued |
| D: testable MVP | DEV-025 | Shared bounded file cache, single-worker refresh lock, timeouts/retry suppression, bundled real snapshots; restart/outage/concurrency tests | Queued |
| D | DEV-026 | Docker regression suite, responsive/accessibility/theme checks, 512 MiB resource checks, release evidence | Queued |
| D | DEV-027 | Methodology/help, free tester messaging and feedback prompts, owner release packet | Queued |

## Product and deployment contract

DEV-016 verification: the pinned Docker image builds Tailwind; all 13 offline
regression tests pass. The three-worker local preview renders and serves sample
KPIs, with a visible fake-data label and working light/dark toggle. Production
entry-point compatibility and dotenv defaults are checked in fresh subprocesses.
No cloud changes, hosted CI, live test emails, or production deployment are included.
Friday automation remains inactive pending its quota/billing preflight. DEV-017
becomes ready only after the owner merges DEV-016.

- Observations carry indicator, value, unit, geography, source/series/link,
  observation period, and successful fetch time. Source age and refresh failure
  are separate. One provider failure must leave the other panels usable.
- Use BLS monthly unemployment, FHFA monthly national HPI, and Federal Reserve Z.1
  quarterly aggregate public-equity market value. The stocks panel is not a return
  index. DEV-021 must verify exact series, reuse rights, attribution, quotas, and
  current endpoints; unresolved permission blocks activation, without vendor signup.
- The equity candidate is `LM883164115` (FRED reference `BOGZ1LM883164115Q`).
  Use Board-published data. No licensed daily quotes or S&P reproduction.
- Add `/healthz` as a lightweight provider-free health endpoint in the product slice.
- Retain Flask/Jinja, Tailwind and vanilla JS. Keep product presentation separate
  from shared data services, composed into the existing service at `/dashboard`.
- Each incoming request can check refresh eligibility once the cache is implemented.
  Refresh at most daily per provider, using a process-shared lock; serve cached data
  to other workers. Bound timeouts, sizes, retries, and disk use. Preserve successful
  values on error; recover from ephemeral storage using a bundled dated real snapshot.
- Terraform owns the existing App Platform spec in `infra/terraform`, imported
  without replacement. Pin versions and prevent accidental destruction. Protect
  local state and encrypted backup; one release operator at a time.
- Ansible in `infra/ansible` orchestrates approved release steps and verification,
  not SSH or independent App Platform spec edits. Production uses buildpacks;
  Docker is local-only. Use an owner-controlled production release branch with
  auto-deploy disabled. Deployment must match the approved SHA.

## Owner gates

1. Disable and verify production auto-deployment before merging the first PR.
2. Review the Terraform import/state procedure and no-change baseline. Every apply
   remains a separate owner-authorized release action.
3. Verify vendor invoices, quotas, spending controls, and unavoidable overage exposure
   before public release. Alerts do not cap spending. Existing approved spend may
   continue; no new/increased charge is authorized by this roadmap.
4. Approve qualified sources before activation. No paid data or account commitment.
5. Validate included-subscription authentication, quota visibility, local permissions,
   and absence of paid fallback before activating Friday automation.

For a cost proposal, identify vendor, purpose, recurring/one-time price, usage risk,
cheaper alternative, and cancellation path. Stop dependent work until explicit
approval; continue unrelated local work. Never infer permission from a free trial.

## Release acceptance and next milestones

All three panels must show qualified real data with sources, units, geography and
dates; unavailable/stale/failure states remain independent. Docker checks cover
cold starts, outages, malformed data, locking and existing forms. Verify keyboard,
mobile/desktop, light/dark themes, and reduced motion. Require reproducible
infrastructure/release procedures, actual cost review, and owner release approval.

The owner recruits five target testers. Advance when three can explain the value
and two return or request a concrete cross-market comparison; use structured
feedback rather than new paid analytics. Then schedule separate four-hour slices
for geography/history, loan/payoff calculations, investment growth, comparison and
timeline. Add accounts/persistence only when saved scenarios are needed and costs
are approved. Decide pricing/support before payments or entitlements.

News feeds, exports, rental listings, Monte Carlo and integrated wealth planning
remain backlog pending customer evidence and approved provider costs.

Source references: [BLS policy](https://www.bls.gov/bls/linksite.htm),
[FHFA datasets](https://www.fhfa.gov/data/house-price-index),
[Federal Reserve policy](https://www.federalreserve.gov/disclaimer.htm),
[DigitalOcean pricing](https://docs.digitalocean.com/products/app-platform/details/pricing/).
