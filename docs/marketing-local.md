# Flask marketing — local maintenance (BOC-34)

Use the repository's `.python-version` (3.13.11 for this check) and `package-lock.json`. Node 24.22.3 / npm 11.19.1 reproduced Tailwind 4.1.11. From an isolated worktree without a `.env` or vendor credentials:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.site.txt
npm ci
npm run build:css
python -m unittest discover -s tests -v
flask --app apps.site:create_app run --host 127.0.0.1
```

Generated `apps/site/static/css/main.css` is untracked; build before running. `npm test` is a placeholder. Stop the Flask development server with Ctrl+C when finished.

## Build and runtime dependencies

| Layer | Where to look | What it does |
| --- | --- | --- |
| CSS build | `package.json`, `package-lock.json`, `postcss.config.js` | Node/npm install the locked tree; the Tailwind CLI compiles the source CSS. Node does not serve the Flask site. |
| Python web runtime | `requirements.site.txt` and root `requirements.txt` both include `requirements.base.txt` | Flask handles routing, Jinja renders the templates, and Werkzeug provides the WSGI utilities. `python-dotenv` loads local configuration; Requests is the HTTP client for the form providers. Gunicorn hosts the WSGI app. Requests and Gunicorn have minimum versions, not exact pins; record the resolved environment with `python -m pip freeze` when reproducing a result. |
| Entrypoint | `Procfile.site` and `apps/site/__init__.py` | The checked-in Procfile starts three Gunicorn workers using `apps.site:create_app()`. The factory registers the marketing routes. This describes the repository, not the active deployment configuration. |

After building CSS, you can check that Gunicorn can load the same factory without binding a port or sending form requests:

```sh
python -m gunicorn --check-config 'apps.site:create_app()'
```

## Mocked browser check

Install Playwright 1.56.1 and its bundled Chromium in an isolated tool directory with compatible Chromium system libraries. Render the page in-process without credentials, then use intercepted static/form requests (no local HTTP server required):

```sh
(
  render=$(mktemp) || exit 1
  trap 'rm -f "$render"' EXIT
  python -c 'import sys; from apps.site import create_app; r = create_app().test_client().get("/"); assert r.status_code == 200; sys.stdout.buffer.write(r.data)' > "$render" &&
  NODE_PATH=/path/to/browser-tooling/node_modules node tests/browser-marketing.cjs "$render" apps/site/static
)
```

The Python suite denies socket creation and Requests transport and mocks provider HTTP calls. Browser checks intercept all requests, abort external ones, and disable service workers. Do not supply real addresses, provider configuration, or production credentials. Tests do not establish real provider behavior or screen-reader speech output.

## Keep / change / defer ledger

- **Keep:** `apps/site` Flask/Jinja, content/assets, the Development Status section and its `#status` link, `/`, `POST /subscribe`, `POST /feedback`, Tailwind/PostCSS and `Procfile.site` (Gunicorn).
- **Retire (OV-M06):** The owner confirmed there are no intended consumers of the public KPIs. The cards, browser fetch and server-side provider aggregation are gone; `GET /api/kpi` now returns `404`. Mailchimp and Resend still serve the two forms. Reverting this retirement would restore public metrics and the provider reads, so review that exposure before approving a revert.
- **Change:** Remove redundant About ID, unused form status markup, personal-data browser logging and unused explicit confirmation-resend helper. Forms accept form data or JSON strings with validated email and bounds. New subscriptions request pending confirmation; repeated pending/subscribed requests do not explicitly send another confirmation. A fresh submission may request pending for an unsubscribed member; cleaned/archived members are not reactivated. Subscription responses do not report individual membership state. Feedback sends escaped HTML plus plain text and uses validated reply-to; it omits IP and page URL. Provider failures are generic and provider calls disable redirects and set connect/read timeouts (not a hard wall-clock deadline).
- **Defer:** `apps/api`, `apps/app`, matching requirements, Procfiles and `.tmuxp.yaml` entries. The Procfiles reference the factories, tmux still names the legacy entrypoints, and the external build/deployment consumers are not verified. Do not remove or change runtime/build configuration on that basis. Throttle state is bounded, hashed and process-local; it resets on restart, does not coordinate Gunicorn workers and may group users behind a proxy. Do not trust arbitrary forwarding headers; any shared/edge controls require separate operational review.

## Configuration names only

- Subscription: `MAILCHIMP_API_KEY`, `MAILCHIMP_SERVER_PREFIX`, `MAILCHIMP_LIST_ID`.
- Feedback: `RESEND_API_KEY`, `FEEDBACK_PROVIDER`, `FEEDBACK_TO`, `FEEDBACK_FROM`.
- Entrypoint/Procfile: `PORT`. The retired KPI integration no longer reads GitHub or DigitalOcean settings from the Flask site. No live configuration or credentials are changed by this code cleanup.

## Rollback

Before merge, leave the candidate unmerged. After merge, identify the exact change to undo and prepare a separately reviewed revert. A documentation-only revert needs no app or CSS change. For a runtime or CSS revert, rebuild CSS and run the offline Flask checks on the revert candidate. Keep the cleanup and KPI retirement separate: reverting KPI retirement would restore the public endpoint and provider reads, so do not use that revert for an unrelated regression. Only a separately authorized operator may act on a production rollback.
