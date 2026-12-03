"""Flask application factory for the Coding Task Factory website."""

from __future__ import annotations

import importlib
import os
from typing import Optional

from flask import Blueprint, Flask, render_template


def _load_blueprint(module_suffix: str) -> Optional[Blueprint]:
    """Import a blueprint from web.<module_suffix> or <module_suffix>, returning None if missing."""
    for mod_name in (f"web.{module_suffix}", module_suffix):
        try:
            module = importlib.import_module(mod_name)
        except ModuleNotFoundError as exc:
            if exc.name in (mod_name, module_suffix):
                continue
            raise
        if hasattr(module, "bp") and isinstance(module.bp, Blueprint):
            return module.bp
        for value in vars(module).values():
            if isinstance(value, Blueprint):
                return value
    return None


def _register_placeholder(
    app: Flask,
    rule: str,
    endpoint: str,
    active_page: str,
    page_title: str,
    description: str,
) -> None:
    """Register a placeholder route rendering coming_soon.html for an unimplemented module."""

    def view(**_kwargs):
        return render_template(
            "coming_soon.html",
            active_page=active_page,
            page_title=page_title,
            description=description,
        )

    app.add_url_rule(rule, endpoint=endpoint, view_func=view)


def create_app() -> Flask:
    """Create and configure the Flask application and register available blueprints."""
    app = Flask(__name__, template_folder="templates", static_folder="static")

    tasks_bp = _load_blueprint("routes_tasks")
    if tasks_bp is not None:
        app.register_blueprint(tasks_bp)
    else:
        _register_placeholder(
            app,
            "/tasks",
            "tasks_placeholder",
            "tasks",
            "Tasks",
            "Task browser will appear here once web/routes_tasks.py is available.",
        )
        _register_placeholder(
            app,
            "/tasks/<task_id>",
            "task_detail_placeholder",
            "tasks",
            "Task Detail",
            "Task detail view will appear here once web/routes_tasks.py is available.",
        )

    validation_bp = _load_blueprint("routes_validation")
    if validation_bp is not None:
        app.register_blueprint(validation_bp)
    else:
        _register_placeholder(
            app,
            "/validation",
            "validation_placeholder",
            "validation",
            "Validation",
            "Member 2 will implement validation checks, rejection breakdown, and task verification here.",
        )

    results_bp = _load_blueprint("routes_results")
    if results_bp is not None:
        app.register_blueprint(results_bp)
    else:
        _register_placeholder(
            app,
            "/",
            "overview_placeholder",
            "overview",
            "Overview",
            "Member 3 will implement the pipeline funnel overview and summary charts here.",
        )
        _register_placeholder(
            app,
            "/results",
            "results_placeholder",
            "results",
            "Evaluation Results",
            "Member 3 will implement model evaluation scorecards and charts here.",
        )
        _register_placeholder(
            app,
            "/run",
            "run_placeholder",
            "run",
            "Run Pipeline",
            "Member 3 will implement live pipeline execution controls and status monitoring here.",
        )

    return app


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    create_app().run(host=host, port=port, debug=False)
