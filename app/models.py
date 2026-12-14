from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def utc_now():
    return datetime.now(timezone.utc)

class Asset(db.Model):
    __tablename__ = "assets"

    id = db.Column(db.Integer, primary_key=True)
    asset_code = db.Column(db.String(30), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    asset_type = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default="NORMAL")
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)

    readings = db.relationship(
        "Reading",
        backref="asset",
        lazy=True,
        cascade="all, delete-orphan"
    )

class Reading(db.Model):
    __tablename__ = "readings"

    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id"),
        nullable=False
    )
    temperature = db.Column(db.Float, nullable=False)
    vibration = db.Column(db.Float, nullable=False)
    current = db.Column(db.Float, nullable=False)
    operating_status = db.Column(db.String(20), default="RUNNING")
    recorded_at = db.Column(db.DateTime(timezone=True), default=utc_now)

class Alert(db.Model):
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id"),
        nullable=False
    )

    asset = db.relationship("Asset", backref="alerts")

    severity = db.Column(db.String(20), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    recommendation = db.Column(db.String(255))
    acknowledged = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)

class MaintenanceRecord(db.Model):
    __tablename__ = "maintenance_records"

    id = db.Column(db.Integer, primary_key=True)

    asset_id = db.Column(
        db.Integer,
        db.ForeignKey("assets.id"),
        nullable=False
    )

    asset = db.relationship("Asset", backref="maintenance_records")

    observation = db.Column(db.Text, nullable=False)
    action_taken = db.Column(db.Text)
    technician = db.Column(db.String(100))
    status = db.Column(db.String(30), default="PLANNED")

    scheduled_date = db.Column(db.Date)
    completed_at = db.Column(db.DateTime(timezone=True))

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now
    )