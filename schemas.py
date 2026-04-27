"""
schemas.py — Marshmallow schemas for request validation and serialization.
"""
from marshmallow import Schema, fields, validate, ValidationError, EXCLUDE


class HabitCreateSchema(Schema):
    """Validates POST /api/habits request body."""
    class Meta:
        unknown = EXCLUDE  # silently drop unknown fields

    slug     = fields.Str(required=True,  validate=validate.Length(min=1, max=64))
    label    = fields.Str(required=True,  validate=validate.Length(min=1, max=128))
    icon     = fields.Str(load_default="📌", validate=validate.Length(max=8))
    cost     = fields.Float(required=True, validate=validate.Range(min=0))
    hours    = fields.Float(required=True, validate=validate.Range(min=0))
    category = fields.Str(load_default="General", validate=validate.Length(max=64))
    is_primary = fields.Bool(load_default=True)
    cta      = fields.Str(load_default=None, allow_none=True, validate=validate.Length(max=256))


class HabitUpdateSchema(Schema):
    """Validates PUT /api/habits/<id> request body. All fields optional."""
    class Meta:
        unknown = EXCLUDE

    label      = fields.Str(validate=validate.Length(min=1, max=128))
    icon       = fields.Str(validate=validate.Length(max=8))
    cost       = fields.Float(validate=validate.Range(min=0))
    hours      = fields.Float(validate=validate.Range(min=0))
    category   = fields.Str(validate=validate.Length(max=64))
    is_primary = fields.Bool()
    cta        = fields.Str(allow_none=True, validate=validate.Length(max=256))


class WhatIfQuerySchema(Schema):
    """Validates GET /api/whatif query params."""
    habit     = fields.Str(load_default="coffee")
    reduction = fields.Float(load_default=0.5, validate=validate.Range(min=0.0, max=1.0))


habit_create_schema = HabitCreateSchema()
habit_update_schema = HabitUpdateSchema()
whatif_query_schema = WhatIfQuerySchema()