"""
app.py — HabitCost Flask backend
────────────────────────────────────────────────────────────────────────────
Features:
  • SQLAlchemy ORM  (SQLite by default, swap via DATABASE_URL env var)
  • Full CRUD REST API for habits
  • /api/whatif scenario calculator
  • /api/summary  aggregated dashboard stats
  • /api/insights/monthly  monthly cost breakdown
  • Marshmallow input validation
  • Flask-CORS for frontend separation
  • Centralized JSON error handlers
  • Environment config via python-dotenv
────────────────────────────────────────────────────────────────────────────
Run:
    python app.py
Or with gunicorn in production:
    gunicorn -w 4 -b 0.0.0.0:5050 "app:create_app()"
"""

import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from marshmallow import ValidationError

from models import db, Habit, seed_database
from schemas import habit_create_schema, habit_update_schema, whatif_query_schema

load_dotenv()  # reads .env if present


# ── App factory ──────────────────────────────────────────────────────────────

def create_app() -> Flask:
    app = Flask(__name__, static_folder="static")

    # ── Config ────────────────────────────────────────────────────────────────
    app.config["SECRET_KEY"]               = os.getenv("SECRET_KEY", "dev-secret-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"]  = os.getenv("DATABASE_URL", "sqlite:///habitcost.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JSON_SORT_KEYS"]           = False

    # ── Extensions ────────────────────────────────────────────────────────────
    db.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # ── DB init ───────────────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()
        seed_database()

    # ── Error handlers ────────────────────────────────────────────────────────

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": "Bad request", "detail": str(e)}), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found", "detail": str(e)}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(422)
    def unprocessable(e):
        return jsonify({"error": "Unprocessable entity", "detail": str(e)}), 422

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error"}), 500

    # ── Static / SPA ──────────────────────────────────────────────────────────

    @app.route("/")
    def index():
        return send_from_directory("static", "index.html")

    # ── API: Summary ──────────────────────────────────────────────────────────

    @app.route("/api/summary")
    def api_summary():
        habits = Habit.query.all()
        return jsonify({
            "total_cost":  round(sum(h.cost  for h in habits), 2),
            "total_hours": round(sum(h.hours for h in habits), 1),
            "habit_count": len(habits),
            "year":        datetime.now(timezone.utc).year,
        })

    # ── API: Habits list ──────────────────────────────────────────────────────

    @app.route("/api/habits", methods=["GET"])
    def api_get_habits():
        query = Habit.query

        category = request.args.get("category")
        if category:
            query = query.filter(Habit.category.ilike(f"%{category}%"))

        primary_param = request.args.get("primary")
        if primary_param is not None:
            query = query.filter(Habit.is_primary == (primary_param.lower() == "true"))

        habits    = query.order_by(Habit.cost.desc()).all()
        primary   = [h.to_dict() for h in habits if h.is_primary]
        secondary = [h.to_dict() for h in habits if not h.is_primary]

        return jsonify({
            "summary": {
                "total_cost":  round(sum(h.cost  for h in habits), 2),
                "total_hours": round(sum(h.hours for h in habits), 1),
                "year":        datetime.now(timezone.utc).year,
            },
            "primary_habits":   primary,
            "secondary_habits": secondary,
        })

    # ── API: Single habit ─────────────────────────────────────────────────────

    @app.route("/api/habits/<int:habit_id>", methods=["GET"])
    def api_get_habit(habit_id: int):
        habit = db.get_or_404(Habit, habit_id)
        return jsonify(habit.to_dict())

    # ── API: Create habit ─────────────────────────────────────────────────────

    @app.route("/api/habits", methods=["POST"])
    def api_create_habit():
        body = request.get_json(silent=True)
        if not body:
            return jsonify({"error": "Request body must be JSON"}), 400

        try:
            data = habit_create_schema.load(body)
        except ValidationError as err:
            return jsonify({"error": "Validation failed", "detail": err.messages}), 422

        if Habit.query.filter_by(slug=data["slug"]).first():
            return jsonify({"error": f"Habit '{data['slug']}' already exists"}), 409

        habit = Habit(**data)
        db.session.add(habit)
        db.session.commit()
        return jsonify(habit.to_dict()), 201

    # ── API: Update habit ─────────────────────────────────────────────────────

    @app.route("/api/habits/<int:habit_id>", methods=["PUT", "PATCH"])
    def api_update_habit(habit_id: int):
        habit = db.get_or_404(Habit, habit_id)
        body  = request.get_json(silent=True)
        if not body:
            return jsonify({"error": "Request body must be JSON"}), 400

        try:
            data = habit_update_schema.load(body)
        except ValidationError as err:
            return jsonify({"error": "Validation failed", "detail": err.messages}), 422

        for field, value in data.items():
            setattr(habit, field, value)
        habit.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return jsonify(habit.to_dict())

    # ── API: Delete habit ─────────────────────────────────────────────────────

    @app.route("/api/habits/<int:habit_id>", methods=["DELETE"])
    def api_delete_habit(habit_id: int):
        habit = db.get_or_404(Habit, habit_id)
        db.session.delete(habit)
        db.session.commit()
        return jsonify({"deleted": habit_id, "slug": habit.slug})

    # ── API: What If calculator ────────────────────────────────────────────────

    @app.route("/api/whatif", methods=["GET"])
    def api_whatif():
        try:
            params = whatif_query_schema.load(request.args)
        except ValidationError as err:
            return jsonify({"error": "Invalid parameters", "detail": err.messages}), 422

        habit = Habit.query.filter_by(slug=params["habit"]).first()
        if not habit:
            return jsonify({"error": f"Habit '{params['habit']}' not found"}), 404

        reduction   = params["reduction"]
        saved_cost  = round(habit.cost  * reduction, 2)
        saved_hours = round(habit.hours * reduction, 1)

        return jsonify({
            "habit":           habit.label,
            "slug":            habit.slug,
            "reduction_pct":   round(reduction * 100),
            "saved_cost":      saved_cost,
            "saved_hours":     saved_hours,
            "five_year_value": round(saved_cost * 5, 2),
            "ten_year_value":  round(saved_cost * 10, 2),
        })

    # ── API: Monthly insights ─────────────────────────────────────────────────

    @app.route("/api/insights/monthly")
    def api_monthly_insights():
        habits = Habit.query.filter_by(is_primary=True).order_by(Habit.cost.desc()).all()
        return jsonify({
            "period": "monthly",
            "habits": [
                {
                    "slug":          h.slug,
                    "label":         h.label,
                    "icon":          h.icon,
                    "monthly_cost":  round(h.cost  / 12, 2),
                    "monthly_hours": round(h.hours / 12, 1),
                }
                for h in habits
            ],
            "total_monthly_cost":  round(sum(h.cost  for h in habits) / 12, 2),
            "total_monthly_hours": round(sum(h.hours for h in habits) / 12, 1),
        })

    # ── API: Health check ─────────────────────────────────────────────────────

    @app.route("/api/health")
    def api_health():
        try:
            return jsonify({
                "status":    "ok",
                "db_habits": Habit.query.count(),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
        except Exception as e:
            return jsonify({"status": "error", "detail": str(e)}), 500

    return app


# ── Entrypoint ────────────────────────────────────────────────────────────────

app = create_app()

if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5050))
    debug = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1")
    print(f"\n  HabitCost running -> http://localhost:{port}")
    print(f"  Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"  Debug: {debug}\n")
    app.run(debug=debug, port=port)