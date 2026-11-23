# OppVest development

- Read `docs/roadmap.md` and `docs/sprint-workflow.md` before selecting work.
- Preserve owner edits. Use `codex/` branches and isolate work when the checkout is dirty.
- One sprint PR may be open. Address its review requests or stop while it awaits review.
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
  Quota is a separate limit: unattended work requires reliable quota visibility, a 20%
  reserve, weekly capacity, and no paid fallback. If these cannot be established, stop.
