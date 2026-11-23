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

Each row is one sprint, ticket, and PR, at most four hours shared by the Project
Manager and Engineer, including checks, tests, and handoff. Proceed in order only
after the preceding PR is merged. Never add work to fill the time budget.

States: **Queued → Ready → Awaiting review → Complete**; **Blocked** records a
specific unmet dependency, owner decision, or operational prerequisite. Ready means
all dependencies and owner gates are satisfied. Complete requires independently
verified GitHub merge evidence; a closed/unmerged PR remains incomplete. Stored
states are reconciled against current GitHub evidence at each Friday run. Any open
repository PR blocks all new delegation, even if a later ticket appears Ready.

| Milestone | Ticket | Deliverable / acceptance | State |
| --- | --- | --- | --- |
| A: reproducible preview | DEV-016 | Docker, fake providers, setup docs, home/API/form smoke checks; clean-checkout reproduction | Awaiting review — [PR #19](https://github.com/BocanStudio/OppVest/pull/19) |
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

## Sprint task and acceptance records

### DEV-016 — Reproducible development and workflow

- **Tasks/features:** reconcile dependency files without changing the original dirty
  checkout; provide local Docker, deterministic fake providers, built CSS, setup
  instructions, regression checks, and the Friday manager/engineer operating contract.
- **Dependencies:** audited baseline `62e8646`; no preceding sprint.
- **Acceptance:** a clean committed export builds; home/CSS/forms/KPI and offline
  failures pass in Docker; production entry-point compatibility is checked; manager
  gates and PR verification pass controlled scenarios. Original edits remain intact.
- **Owner decisions:** disable/verify production auto-deployment before merge;
  validate quota, permissions, scheduled delegation and billing before activation.
- **PR:** [#19](https://github.com/BocanStudio/OppVest/pull/19), open; not complete.

### DEV-017 — Three-market fixture dashboard

- **Tasks/features:** define the shared observation contract; build product views at
  `/dashboard`, JSON at `/api/markets`, and provider-free `/healthz`; compose these
  into the current service using the existing visual style and clearly labeled fixtures.
- **Dependencies:** DEV-016 merged; repository has no open PRs.
- **Acceptance:** all three panels render; source/unit/geography/period/fetch time
  are present; valid, empty, stale and unavailable fixtures remain independent;
  Docker checks and mobile/desktop, keyboard and light/dark inspection pass.
- **Owner decisions:** none beyond the approved public US fixture scope; no real
  provider activation or production release is included.
- **PR:** not created.

### DEV-018 — Existing-flow repairs and free-preview copy

- **Tasks/features:** correct Resend configuration invocation and plaintext feedback;
  escape HTML; bound/validate form input and throttle requests; sanitize provider
  errors/logs; replace historical paid offers and Stripe-in-progress messaging.
- **Dependencies:** DEV-017 merged.
- **Acceptance:** mocked regression checks cover valid/invalid input, bot detection,
  provider failures and throttling; responses expose no vendor detail or personal
  data; newsletter double opt-in remains supported; no live test email is sent.
- **Owner decisions:** no paid plan or offer activation; publishing is a later release.
- **PR:** not created.

### DEV-019 — Terraform adoption code and import procedure

- **Tasks/features:** model the existing App Platform resource without replacement;
  pin Terraform/provider versions; exclude/protect state and plans; document local
  state backup, import, no-change baseline, drift and cost-change review.
- **Dependencies:** DEV-018 merged; sanitized current service specification available.
- **Acceptance:** local format/validation checks pass; configuration retains existing
  identity/size/count/domain and prevents accidental destruction. The owner-run
  import must produce a reviewed no-change baseline before adoption is accepted.
- **Owner decisions:** import/state custody and every apply are separate release
  actions; the Engineer only prepares code/runbooks and never applies or provisions.
- **PR:** not created; owner adoption evidence may remain Blocked after code merge.

### DEV-020 — Owner-run Ansible release and rollback

- **Tasks/features:** add release preflight, approved Terraform orchestration,
  owner-controlled production release branch, manual deployment/SHA verification,
  smoke checks and rollback instructions. Terraform remains the only spec owner.
- **Dependencies:** DEV-019 merged; any operational reliance on imported state waits
  for the owner's verified adoption evidence.
- **Acceptance:** syntax and mocked deployment tests cover success, failure, wrong
  commit and rollback. No production API mutation occurs during development tests.
- **Owner decisions:** release branch setup, auto-deploy removal, apply and deployment
  require the separate owner/release process; no GitHub plan upgrade is assumed.
- **PR:** not created.

### DEV-021 — Qualify all three data sources

- **Tasks/features:** verify exact BLS/FHFA/Board series and endpoints; record access,
  price, public-display/reuse conditions, attribution, units, geography, cadence,
  limits, revisions, freshness and outage behavior; capture small nonpersonal samples.
- **Dependencies:** DEV-020 merged.
- **Acceptance:** all source decisions are evidence-linked and machine-readable
  samples support adapters. Unclear permission is an explicit activation blocker;
  a free API key alone never establishes redistribution rights.
- **Owner decisions:** approve qualified source activation. Paid sources, vendor
  signup/commitments or materially different indicators require explicit decisions.
- **PR:** not created.

### DEV-022 — Jobs indicator end to end

- **Tasks/features:** implement BLS national seasonally adjusted unemployment access,
  normalization and display; keep transport/normalization separate from Flask routes.
- **Dependencies:** DEV-021 merged and BLS source activation approved.
- **Acceptance:** dated observation, percentage units and attribution are correct;
  fixtures cover latest valid data, missing/annual-summary periods, malformed output
  and timeout/outage; other panels remain usable; Docker regressions pass.
- **Owner decisions:** any unresolved BLS access/usage permission blocks activation.
- **PR:** not created.

### DEV-023 — Housing indicator end to end

- **Tasks/features:** implement FHFA national purchase-only HPI access, normalization
  and annual percentage change using matching periods; explain index versus dollars.
- **Dependencies:** DEV-022 merged and FHFA source activation approved.
- **Acceptance:** correct series/seasonal adjustment/period and attribution; annual
  change has known-result tests; missing comparison periods and revisions are safe;
  provider failure does not break other panels; Docker regressions pass.
- **Owner decisions:** reuse conditions and any proposed source substitution.
- **PR:** not created.

### DEV-024 — Quarterly public-equity indicator

- **Tasks/features:** implement Board Z.1 aggregate public-corporate-equity market
  value, candidate `LM883164115`, with quarter, units, source and methodology copy.
- **Dependencies:** DEV-023 merged and Board source activation approved.
- **Acceptance:** correct latest valid quarter and scaling; revised/missing/malformed
  observations and outage are covered; UI clearly distinguishes aggregate value
  from investment return or daily quotes; Docker regressions pass.
- **Owner decisions:** series-specific reuse confirmation; licensed benchmarks remain out.
- **PR:** not created.

### DEV-025 — Shared cache and refresh resilience

- **Tasks/features:** daily eligibility checks, one cross-worker refresh lock per
  provider, bounded timeouts/response sizes/retries/disk use, atomic writes, retry
  suppression, last-known-good data and bundled dated real-data cold-start snapshots.
- **Dependencies:** DEV-024 merged; all three sources qualified and approved.
- **Acceptance:** Docker tests cover concurrent workers, refresh eligibility, partial
  failures, corrupted cache, retry suppression and restart; stale observation age is
  separate from refresh failure; no database, worker or paid storage is provisioned.
- **Owner decisions:** any added service/capacity is a new cost decision, not automatic.
- **PR:** not created.

### DEV-026 — Release-candidate verification

- **Tasks/features:** run integrated Docker regression, responsive/theme/keyboard/
  reduced-motion checks, secret/error inspection and bounded resource checks for the
  existing 512 MiB instance; prepare release/rollback evidence and pending decisions.
- **Dependencies:** DEV-025 merged; current data snapshot and release tooling available.
- **Acceptance:** critical flows pass on a clean image; resource findings and limits
  are recorded; no secrets/provider PII appear in public output; failed checks block
  the release recommendation. No production load test or deployment is performed.
- **Owner decisions:** actual vendor invoices, quotas, overage exposure and spending
  controls must be reviewed before public release; alerts are not spending caps.
- **PR:** not created.

### DEV-027 — Tester handoff and release packet

- **Tasks/features:** methodology/help, final free-preview messaging, feedback prompts,
  known limitations and owner release checklist; prepare structured five-tester tasks.
- **Dependencies:** DEV-026 merged; unresolved release findings explicitly recorded.
- **Acceptance:** users can identify sources/dates and explain each indicator;
  no account/payment is required; final Docker/touched-UI checks pass; owner receives
  exact approved-commit, rollout/rollback and customer-feedback instructions.
- **Owner decisions:** launch authorization, costs/overages and tester recruitment;
  source permissions must be resolved. This PR does not publish or deploy the MVP.
- **PR:** not created.

## Product and deployment contract

DEV-016 verification: the pinned Docker image builds Tailwind; all 13 offline
regression tests pass. The three-worker local preview renders and serves sample
KPIs, with a visible fake-data label and working light/dark toggle. Production
entry-point compatibility and dotenv defaults are checked in fresh subprocesses.
The expanded suite passes 30 Docker tests: the 13 application regressions plus
17 manager readiness, merge-reconciliation, selection and PR-verification scenarios.
No cloud changes, hosted CI, live test emails, or production deployment are included.
The `OppVest Project Manager` action (`oppvest-project-manager`) is created paused
for Friday 08:00 America/Denver. Activation remains gated on verified scheduled
delegation, unattended permissions, quota visibility and no-paid-fallback settings.
DEV-017 becomes ready only after the owner merges DEV-016.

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

Saturday review/release is governed by [release-workflow.md](release-workflow.md).
The standalone **OppVest DevOps Engineer** action (`oppvest-devops-engineer`) is
active for Saturdays 08:00 America/Denver: Senior Engineer review, then Security
Engineer review, then explicit owner acceptance before merge/deployment. It does
not enable the paused Friday action or bypass cost, exact-commit and rollback gates.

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
