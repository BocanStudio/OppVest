# OppVest

OppVest is building a free US dashboard for jobs, housing, and stocks. The current
application is a Flask/Jinja marketing site. The product dashboard is the next
slice; accounts, payments, and calculators are not implemented.

## Local development with Docker

Requires an existing local Docker Engine and Docker Compose. No cloud resources,
vendor accounts, production tokens, or `.env` file are needed. Do not buy a Docker
subscription or another service as part of setup without owner approval.

From the repository root:

```sh
docker compose build
docker compose up -d --wait site
docker compose run --rm tests
```

Open [the local site](http://localhost:5001). All provider data is sample data;
newsletter confirmation and feedback delivery are simulated. The
`X-OppVest-Providers: fake-local-only` response header identifies this mode.
GET `/api/kpi` exercises all four offline provider adapters.

The image builds Tailwind CSS from the checked-in npm lockfile. Rebuild after
source changes; there are no bind mounts, inherited credentials, or `.env` mounts.
The site is published only to `127.0.0.1:5001`. All Requests provider traffic is
intercepted locally and unknown URLs fail closed. The preview uses a normal Docker
bridge for host access; the test container has no network at all. Building
downloads official base images and public dependencies. Build caches and images
use local disk space.

```sh
docker compose logs site
docker compose down
```

Use `docker compose down` after testing. Do not run a global Docker prune; other
projects may be using the same daemon. If port 5001 is occupied, stop that local
service deliberately or change the localhost port mapping in your working copy.

## Native development (optional)

Use Python 3.13, a repository-local virtual environment, and Node 22 with npm.
The Docker image pins Python 3.13.4 and Node 22.14.0 for this baseline. On Apple
Silicon, use native arm64 Node; avoid sharing `node_modules` across architectures.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.local.txt
npm ci
npm run build:css
python -m unittest discover -s tests -v
python -m dev.site
```

Use `npm run dev:css` in a separate terminal for CSS watching. `python -m dev.site`
forces fake credentials, disables dotenv loading, and replaces Requests HTTP
transport before loading the application. Unknown Requests URLs fail closed.
This is a local test tool, not a production entry point. The Compose test service
additionally provides operating-system network isolation.

`OPPVEST_FAKE_SCENARIO=unavailable python -m dev.site` simulates provider outages.
The existing form failure behavior is not yet hardened; DEV-018 tracks that work.

## Production compatibility and secrets

DigitalOcean continues to build from `requirements.site.txt`, `npm ci`, and
`npm run build:css`, running Gunicorn against `apps.site:create_app()`. The current
cloud command's `apps.site.app:create_app()` import also remains compatible.
Do not use `Dockerfile.dev`, Compose, or `dev.site` in production.

The production entry point still loads a local ignored `.env` by default.
`OPPVEST_LOAD_DOTENV=0` disables that loading. Deployment secrets belong in
DigitalOcean's runtime environment, never in Git, build arguments, PR bodies,
screenshots, or fixtures.

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Application secret; never use the local example in production |
| `MAILCHIMP_API_KEY`, `MAILCHIMP_SERVER_PREFIX`, `MAILCHIMP_LIST_ID` | Newsletter double opt-in and counts |
| `FEEDBACK_PROVIDER`, `RESEND_API_KEY`, `FEEDBACK_FROM`, `FEEDBACK_TO` | Feedback delivery (`FEEDBACK_PROVIDER=resend`) |
| `GITHUB_OWNER`, `GITHUB_REPO`, `GITHUB_TOKEN` | Development metrics |
| `DO_API_TOKEN`, `DO_APP_ID` | Read-only deployment metrics |

Current production auto-deployment must be disabled by the owner/release agent
before merging any sprint PR. A merge and a release are separate owner decisions.
No production setting is changed by this development setup.

See the [roadmap](docs/roadmap.md), [sprint workflow](docs/sprint-workflow.md), and
[contribution guide](.github/CONTRIBUTING.md).
