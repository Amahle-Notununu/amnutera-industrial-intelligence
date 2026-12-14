from app import create_app
from app.simulator import seed_demo_data

app = create_app()

with app.app_context():
    asset_count, reading_count = seed_demo_data()

    print("AMNUTERA DEMO DATA INITIALISED")
    print(f"Registered assets: {asset_count}")
    print(f"Initial readings created: {reading_count}")
