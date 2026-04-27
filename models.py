"""
models.py — SQLAlchemy database models for HabitCost
"""
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Habit(db.Model):
    """
    Represents a trackable financial/time habit.
    Stores annual cost, annual hours, category, display metadata,
    and an optional CTA suggestion string.
    """
    __tablename__ = "habits"

    id          = db.Column(db.Integer, primary_key=True)
    slug        = db.Column(db.String(64), unique=True, nullable=False)   # e.g. "coffee"
    label       = db.Column(db.String(128), nullable=False)               # e.g. "Daily Coffee"
    icon        = db.Column(db.String(8), nullable=False, default="📌")
    cost        = db.Column(db.Float, nullable=False, default=0.0)        # annual $ cost
    hours       = db.Column(db.Float, nullable=False, default=0.0)        # annual hours
    category    = db.Column(db.String(64), nullable=False, default="General")
    is_primary  = db.Column(db.Boolean, nullable=False, default=True)
    cta         = db.Column(db.String(256), nullable=True)                # action suggestion
    created_at  = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at  = db.Column(db.DateTime,
                            default=lambda: datetime.now(timezone.utc),
                            onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            "id":         self.id,
            "slug":       self.slug,
            "label":      self.label,
            "icon":       self.icon,
            "cost":       self.cost,
            "hours":      self.hours,
            "category":   self.category,
            "is_primary": self.is_primary,
            "cta":        self.cta,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self) -> str:
        return f"<Habit {self.slug} ${self.cost}/yr>"


# ── Seed data ────────────────────────────────────────────────────────────────

SEED_HABITS = [
    # Primary habits
    dict(slug="coffee",    label="Daily Coffee",        icon="☕", cost=1560, hours=130, category="Food & Drink",  is_primary=True,  cta="Reduce by half → Save $780 + 65 hrs"),
    dict(slug="rideshare", label="Uber / Lyft",         icon="🚗", cost=920,  hours=45,  category="Transport",     is_primary=True,  cta="Walk 2×/week → Save $184 + 9 hrs"),
    dict(slug="takeout",   label="Takeout Lunches",     icon="🥡", cost=2340, hours=80,  category="Food & Drink",  is_primary=True,  cta="Meal prep 3×/week → Save $936 + 32 hrs"),
    dict(slug="groceries", label="Groceries",           icon="🛒", cost=1200, hours=60,  category="Essentials",    is_primary=True,  cta="Plan weekly → Save $240 + 12 hrs"),
    dict(slug="streaming", label="Streaming Subs",      icon="📺", cost=240,  hours=10,  category="Entertainment", is_primary=True,  cta="Audit subscriptions → Save $96 + 4 hrs"),
    # Secondary habits
    dict(slug="shopping",  label="Online Shopping",     icon="🛍️", cost=680,  hours=22,  category="Shopping",      is_primary=False, cta=None),
    dict(slug="utilities", label="Utilities (Electric)", icon="⚡", cost=480,  hours=8,   category="Home",          is_primary=False, cta=None),
    dict(slug="medicine",  label="Medicine",            icon="💊", cost=360,  hours=15,  category="Health",        is_primary=False, cta=None),
    dict(slug="transport", label="Transportation",      icon="🚌", cost=540,  hours=35,  category="Travel",        is_primary=False, cta=None),
]


def seed_database() -> None:
    """Insert seed data if the habits table is empty."""
    if Habit.query.count() == 0:
        for data in SEED_HABITS:
            db.session.add(Habit(**data))
        db.session.commit()
        print(f"  ✓ Seeded {len(SEED_HABITS)} habits")
    else:
        print(f"  · Database already has {Habit.query.count()} habits, skipping seed")