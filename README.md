
# AMNUTERA Industrial Intelligence

**Engineering the Next.**

An industrial asset monitoring and predictive maintenance simulation platform demonstrating how software can support equipment monitoring, abnormal-condition detection and maintenance planning.

## Project Overview

AMNUTERA Industrial Intelligence is a software-based engineering project that simulates the monitoring of industrial equipment.

The platform represents three asset categories:
- Electric motors
- Industrial pumps
- Conveyor systems

It generates simulated operating measurements and evaluates them against illustrative operating thresholds.

## Core Features

- Industrial asset registration and management
- Simulated temperature, vibration and current measurements
- Monitoring cycle execution
- Threshold-based abnormal-condition detection
- Warning and critical alerts
- Alert acknowledgement
- Historical measurement analytics
- Maintenance record creation and status tracking
- Operational dashboard

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| Visualisation | Chart.js |
| Templating | Jinja2 |
| Version Control | Git |

## Installation and Setup

1. Clone the repository:

   `git clone https://github.com/Amahle-Notununu/amnutera-industrial-intelligence.git`

2. Enter the project directory:

   `cd amnutera-industrial-intelligence`

3. Create a virtual environment:

   `python -m venv .venv`

4. Activate the environment on Windows:

   `.venv\Scripts\Activate.ps1`

5. Install dependencies:

   `python -m pip install -r requirements.txt`

6. Start the application:

   `python run.py`

7. Open `http://127.0.0.1:5000` in your browser.

## Engineering Scope and Limitations

This project uses simulated measurements and does not connect to physical industrial equipment or live sensors.

Abnormal conditions are identified using illustrative threshold-based rules. These are not manufacturer-approved operating limits.

The platform demonstrates monitoring, condition assessment, alert generation and maintenance record management. It does not claim to provide verified equipment fault diagnosis or validated machine-learning predictions.

## Project Status

Active development.

## Author

**Amahle Notununu**

Electrical and Computer Systems Engineering

**AMNUTERA - Engineering the Next.**