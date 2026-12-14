from flask import Blueprint, render_template, jsonify, redirect, url_for, flash, request
from datetime import date, datetime, timezone
from app.models import Asset, Reading, Alert, MaintenanceRecord, db
from app.simulator import run_monitoring_cycle

main = Blueprint("main", __name__)

@main.route("/")
def dashboard():
    assets = Asset.query.order_by(Asset.asset_code).all()

    total_assets = len(assets)
    active_alerts = Alert.query.filter_by(acknowledged=False).count()

    latest_readings = Reading.query.order_by(
        Reading.recorded_at.desc()
    ).limit(10).all()

    return render_template(
        "dashboard.html",
        assets=assets,
        total_assets=total_assets,
        active_alerts=active_alerts,
        latest_readings=latest_readings
    )

@main.route("/api/monitoring/run", methods=["POST"])
def monitoring_run():
    results = run_monitoring_cycle()

    return jsonify({
        "success": True,
        "message": "Monitoring cycle completed.",
        "results": results,
    })

@main.route("/analytics")
def analytics():
    assets = Asset.query.order_by(Asset.asset_code).all()

    readings = (
        Reading.query
        .order_by(Reading.recorded_at.desc())
        .limit(90)
        .all()
    )
    readings.reverse()

    labels = [
        reading.recorded_at.strftime("%H:%M:%S")
        for reading in readings
    ]

    def build_datasets(field):
        datasets = []

        for asset in assets:
            asset_readings = {
                reading.id: getattr(reading, field)
                for reading in readings
                if reading.asset_id == asset.id
            }

            datasets.append({
                "label": asset.name,
                "data": [
                    asset_readings.get(reading.id)
                    for reading in readings
                ],
            })

        return datasets

    return render_template(
        "analytics.html",
        chart_labels=labels,
        temperature_datasets=build_datasets("temperature"),
        vibration_datasets=build_datasets("vibration"),
        current_datasets=build_datasets("current"),
        reading_count=len(readings),
        asset_count=len(assets),
    )

@main.route("/alerts")
def alerts():
    all_alerts = Alert.query.order_by(
        Alert.created_at.desc()
    ).all()

    active_count = Alert.query.filter_by(acknowledged=False).count()

    critical_count = Alert.query.filter_by(
        severity="CRITICAL",
        acknowledged=False
    ).count()

    warning_count = Alert.query.filter_by(
        severity="WARNING",
        acknowledged=False
    ).count()

    return render_template(
        "alerts.html",
        alerts=all_alerts,
        active_count=active_count,
        critical_count=critical_count,
        warning_count=warning_count
    )

@main.route("/alerts/acknowledge/<int:alert_id>", methods=["POST"])
def acknowledge_alert(alert_id):
    alert = db.session.get(Alert, alert_id)

    if alert is None:
        return jsonify({
            "success": False,
            "message": "Alert not found."
        }), 404

    alert.acknowledged = True
    db.session.commit()

    flash("Alert successfully acknowledged.", "success")

    return redirect(url_for("main.alerts"))

@main.route("/maintenance")
def maintenance():
    records = MaintenanceRecord.query.order_by(
        MaintenanceRecord.created_at.desc()
    ).all()

    assets = Asset.query.order_by(Asset.asset_code).all()

    total_records = len(records)

    planned_count = MaintenanceRecord.query.filter_by(
        status="PLANNED"
    ).count()

    progress_count = MaintenanceRecord.query.filter_by(
        status="IN PROGRESS"
    ).count()

    completed_count = MaintenanceRecord.query.filter_by(
        status="COMPLETED"
    ).count()

    return render_template(
        "maintenance.html",
        records=records,
        assets=assets,
        total_records=total_records,
        planned_count=planned_count,
        progress_count=progress_count,
        completed_count=completed_count
    )

@main.route("/maintenance/create", methods=["POST"])
def create_maintenance():
    asset_id = request.form.get("asset_id", type=int)
    observation = request.form.get("observation", "").strip()
    action_taken = request.form.get("action_taken", "").strip()
    technician = request.form.get("technician", "").strip()
    status = request.form.get("status", "").strip()
    scheduled_date_value = request.form.get("scheduled_date", "").strip()

    allowed_statuses = ["PLANNED", "IN PROGRESS", "COMPLETED"]

    asset = db.session.get(Asset, asset_id) if asset_id else None

    if asset is None:
        flash("Please select a valid asset.", "error")
        return redirect(url_for("main.maintenance"))

    if not observation:
        flash("An observation is required.", "error")
        return redirect(url_for("main.maintenance"))

    if status not in allowed_statuses:
        flash("Invalid maintenance status.", "error")
        return redirect(url_for("main.maintenance"))

    scheduled_date = None

    if scheduled_date_value:
        try:
            scheduled_date = date.fromisoformat(scheduled_date_value)
        except ValueError:
            flash("Please enter a valid scheduled date.", "error")
            return redirect(url_for("main.maintenance"))

    record = MaintenanceRecord(
        asset_id=asset.id,
        observation=observation,
        action_taken=action_taken or None,
        technician=technician or None,
        status=status,
        scheduled_date=scheduled_date,
        completed_at=(
            datetime.now(timezone.utc)
            if status == "COMPLETED"
            else None
        )
    )

    db.session.add(record)
    db.session.commit()

    flash("Maintenance record successfully created.", "success")

    return redirect(url_for("main.maintenance"))

@main.route(
    "/maintenance/update/<int:record_id>",
    methods=["POST"]
)
def update_maintenance(record_id):
    record = db.session.get(MaintenanceRecord, record_id)

    if record is None:
        flash("Maintenance record not found.", "error")
        return redirect(url_for("main.maintenance"))

    status = request.form.get("status", "").strip()

    allowed_statuses = ["PLANNED", "IN PROGRESS", "COMPLETED"]

    if status not in allowed_statuses:
        flash("Invalid maintenance status.", "error")
        return redirect(url_for("main.maintenance"))

    record.status = status

    if status == "COMPLETED":
        if record.completed_at is None:
            record.completed_at = datetime.now(timezone.utc)
    else:
        record.completed_at = None

    db.session.commit()

    flash("Maintenance record updated successfully.", "success")
    return redirect(url_for("main.maintenance"))

@main.route("/assets")
def assets():
    all_assets = Asset.query.order_by(Asset.asset_code).all()

    total_assets = len(all_assets)

    normal_count = Asset.query.filter_by(status="NORMAL").count()
    warning_count = Asset.query.filter_by(status="WARNING").count()
    critical_count = Asset.query.filter_by(status="CRITICAL").count()

    return render_template(
        "assets.html",
        assets=all_assets,
        total_assets=total_assets,
        normal_count=normal_count,
        warning_count=warning_count,
        critical_count=critical_count
    )

@main.route("/assets/create", methods=["POST"])
def create_asset():
    asset_code = request.form.get("asset_code", "").strip().upper()
    name = request.form.get("name", "").strip()
    asset_type = request.form.get("asset_type", "").strip()
    location = request.form.get("location", "").strip()

    allowed_types = [
        "Electric Motor",
        "Industrial Pump",
        "Conveyor System"
    ]

    if not all([asset_code, name, asset_type, location]):
        flash("Please complete all asset fields.", "error")
        return redirect(url_for("main.assets"))

    if asset_type not in allowed_types:
        flash("Invalid asset type.", "error")
        return redirect(url_for("main.assets"))

    existing_asset = Asset.query.filter_by(
        asset_code=asset_code
    ).first()

    if existing_asset:
        flash("An asset with this code already exists.", "error")
        return redirect(url_for("main.assets"))

    asset = Asset(
        asset_code=asset_code,
        name=name,
        asset_type=asset_type,
        location=location,
        status="NORMAL"
    )

    db.session.add(asset)
    db.session.commit()

    flash("Asset successfully registered.", "success")
    return redirect(url_for("main.assets"))