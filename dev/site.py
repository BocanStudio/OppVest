"""Run `python -m dev.site` or Gunicorn's `dev.site:create_app()` locally."""

from dev.fake_providers import install

# Install at import time, before any production provider module can read .env.
install()

from apps.site import create_app as create_site_app  # noqa: E402


def create_app():
    app = create_site_app()
    app.config["LOCAL_FAKE_PROVIDERS"] = True

    @app.after_request
    def mark_fake_provider_response(response):
        response.headers["X-OppVest-Providers"] = "fake-local-only"
        return response

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5001)
