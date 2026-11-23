# OppVest development

- Saturday release work follows `docs/release-workflow.md`. The DevOps Engineer may
  spawn a Senior Engineer and then a Security Engineer, sequentially, for read-only
  reviews. It reports both results and waits for explicit owner acceptance tied to
  the exact reviewed head and base before any merge or production change. The
  release exception below never authorizes Friday development agents to deploy.
- Only the DevOps release role, after that acceptance and satisfied cost/rollback
  gates, may merge/deploy the approved change and restore the previous healthy
  deployment on failure. No new/increased vendor charge is authorized. Never treat
  an agent's review verdict as the owner's approval; changed code invalidates approval.

- Read `docs/roadmap.md` and `docs/sprint-workflow.md` before selecting work.
- Preserve owner edits. Use `codex/` branches and isolate work when the checkout is dirty.
- The authoritative MVP goals and sprint tasks are in `docs/roadmap.md`. Read the
  current remote master version at each scheduled run, not a stale checkout or chat.
- The Friday Project Manager checks deployment health and all GitHub PRs read-only.
  Any open PR or deployment issue means report and stop; do not assign repairs or
  review revisions automatically. Closed/unmerged PRs do not complete a sprint.
- Only after readiness checks pass may the Project Manager spawn exactly one Engineer
  subagent for the earliest eligible sprint. Wait for it, independently verify its PR
  and test evidence, then end the session with a handoff. No further polling or auto-archive.
- The Engineer implements one sprint in an isolated checkout, tests with local Docker,
  updates the roadmap, commits/pushes a codex/ branch, and opens one PR to master.
  Incomplete work uses a draft PR. Neither role starts another sprint in the same run.
- Reconcile roadmap completion only from GitHub's verified merged PR evidence.
- Use one exclusive local run lock for the whole manager/engineer session; never
  remove a lock held by another run or bypass unavailable quota/billing evidence.
- Develop and test locally with Docker and fake providers. Never send test email or
  subscriptions to live providers. Use the commands in README.md.
- Existing approved subscriptions may continue. Before any new/increased charge or
  paid usage, present the vendor, amount, usage exposure, alternative, and cancellation
  path, and obtain explicit owner approval. Never buy credits or use API-billed fallback.
- Never merge, deploy, apply Terraform, change production settings, create paid resources,
  or accept vendor commitments during a development sprint. Stop at a reviewable PR.
- Before the first merge, the owner/release agent must disable the current DigitalOcean
  auto-deployment on pushes to master and verify the resulting configuration.
- Keep secrets, state, saved plans, provider responses containing personal data, and `.env`
  out of Git and PR artifacts. Do not add hosted CI with possible paid usage without approval.
- Retain Flask/Jinja, Tailwind, vanilla JS, and current package names for the MVP.
- Keep provider logic out of route handlers. Test failure isolation with fake responses.
- The Friday sprint is at most four hours, with 20% of the five-hour window unused.
  Both agents share that budget and must finish by noon America/Denver. Quota is a
  separate limit: unattended work requires reliable quota visibility, a 20% reserve,
  weekly capacity, included-subscription authentication, and no paid fallback.
  If these cannot be established, report and stop without spawning the Engineer.
