from flask import Blueprint, render_template

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template(
        "index.html",
        title="OppVest - Discover Investment Opportunities",
        features=[
            {"title": "Real-Time Signals", "desc": "Early alerts on market shifts."},
            {"title": "Curated Feeds", "desc": "Noise-free data for faster decisions."},
            {"title": "Simple Workflow", "desc": "Capture, track, and act in one place."}
        ]
    )
