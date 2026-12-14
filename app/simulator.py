import random

from app.models import db, Asset, Reading, Alert

DEMO_ASSETS = [
    {
        "asset_code": "MTR-001",
        "name": "Main Drive Motor",
        "asset_type": "Electric Motor",
        "location": "Production Plant A",
    },
    {
        "asset_code": "PMP-001",
        "name": "Cooling Water Pump",
        "asset_type": "Industrial Pump",
        "location": "Pump Station 01",
    },
    {
        "asset_code": "CON-001",
        "name": "Primary Conveyor",
        "asset_type": "Conveyor System",
        "location": "Material Handling Line",
    },
]

NORMAL_RANGES = {
    "Electric Motor": {
        "temperature": (55.0, 68.0),
        "vibration": (1.0, 2.8),
        "current": (8.0, 15.0),
    },
    "Industrial Pump": {
        "temperature": (48.0, 65.0),
        "vibration": (1.2, 3.2),
        "current": (10.0, 18.0),
    },
    "Conveyor System": {
        "temperature": (40.0, 58.0),
        "vibration": (0.8, 2.5),
        "current": (5.0, 12.0),
    },
}

THRESHOLDS = {
    "temperature": {"warning": 75.0, "critical": 90.0},
    "vibration": {"warning": 4.5, "critical": 7.0},
    "current": {"warning": 20.0, "critical": 25.0},
}

def seed_demo_data():
    for asset_data in DEMO_ASSETS:
        existing_asset = Asset.query.filter_by(
            asset_code=asset_data["asset_code"]
        ).first()

        if existing_asset is None:
            db.session.add(Asset(**asset_data))

    db.session.commit()

    assets = Asset.query.order_by(Asset.asset_code).all()
    readings_created = 0

    for asset in assets:
        if not asset.readings:
            db.session.add(generate_reading(asset))
            readings_created += 1

    db.session.commit()
    return len(assets), readings_created

def generate_reading(asset):
    ranges = NORMAL_RANGES[asset.asset_type]

    values = {
        "temperature": round(random.uniform(*ranges["temperature"]), 2),
        "vibration": round(random.uniform(*ranges["vibration"]), 2),
        "current": round(random.uniform(*ranges["current"]), 2),
    }

    # Introduce occasional simulated abnormal conditions.
    if random.random() < 0.25:
        metric = random.choice(list(values.keys()))
        values[metric] = round(
            random.uniform(
                THRESHOLDS[metric]["warning"] + 1,
                THRESHOLDS[metric]["critical"] + 3
            ),
            2
        )

    return Reading(
        asset_id=asset.id,
        temperature=values["temperature"],
        vibration=values["vibration"],
        current=values["current"],
        operating_status="RUNNING",
    )

def assess_reading(reading):
    results = []

    measurements = {
        "temperature": reading.temperature,
        "vibration": reading.vibration,
        "current": reading.current,
    }

    for metric, value in measurements.items():
        limits = THRESHOLDS[metric]

        if value >= limits["critical"]:
            results.append({
                "severity": "CRITICAL",
                "metric": metric,
                "value": value,
                "message": f"{metric.title()} is critically high: {value}",
            })
        elif value >= limits["warning"]:
            results.append({
                "severity": "WARNING",
                "metric": metric,
                "value": value,
                "message": f"{metric.title()} is above the warning threshold: {value}",
            })

    return results

def run_monitoring_cycle():
    assets = Asset.query.order_by(Asset.asset_code).all()
    results = []

    for asset in assets:
        reading = generate_reading(asset)
        db.session.add(reading)
        db.session.flush()

        conditions = assess_reading(reading)

        if any(item["severity"] == "CRITICAL" for item in conditions):
            asset.status = "CRITICAL"
        elif conditions:
            asset.status = "WARNING"
        else:
            asset.status = "NORMAL"

        # Avoid repeatedly creating unacknowledged alerts for the same asset.
        active_alert = Alert.query.filter_by(
            asset_id=asset.id,
            acknowledged=False
        ).first()

        if conditions and active_alert is None:
            highest = next(
                (item for item in conditions if item["severity"] == "CRITICAL"),
                conditions[0]
            )

            recommendation = (
                "Investigate the abnormal condition and inspect the asset "
                "before returning it to normal operation."
            )

            db.session.add(Alert(
                asset_id=asset.id,
                severity=highest["severity"],
                message=highest["message"],
                recommendation=recommendation,
            ))

        results.append({
            "asset": asset.name,
            "status": asset.status,
            "temperature": reading.temperature,
            "vibration": reading.vibration,
            "current": reading.current,
            "alerts_detected": len(conditions),
        })

    db.session.commit()
    return results
