# 🤖 SitePulse-Robotics — Fleet Telemetry & Site Intelligence

**SitePulse-Robotics** is a full-stack robot fleet monitoring and operator control system designed to mirror real-world autonomous construction platforms.

## 🏗️ Architecture

The system is built with a decoupled ingest/broadcast architecture to ensure low latency and high reliability:

1.  **FastAPI Backend**: An async Python service that manages REST endpoints and dual WebSocket paths (Robot Ingest & Operator Broadcast).
2.  **Robot Simulator**: A multi-agent simulation engine that generates realistic sensor data (GPS, battery, IMU) and handles remote commands.
3.  **Redis Pub/Sub**: The central nervous system that bridges telemetry from the ingest pipeline to the dashboard and sends commands back to the field.
4.  **React Dashboard**: A real-time operator interface with live map, telemetry charts, and fleet status overview.
5.  **PostgreSQL**: Persistent storage for telemetry history, job-site logs, and robot configurations.

## 🚀 Quick Start

Ensure you have **Docker** and **docker-compose** installed.

```bash
# Clone the repository (and navigate to the robosite folder)
# Create .env from template
cp .env.example .env

# Start the entire stack
docker-compose up --build
```

- **Dashbaord**: [http://localhost:3000](http://localhost:3000)
- **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

## 🛠️ Technology Stack

| Layer | Tech | Rationale |
| :--- | :--- | :--- |
| **Backend** | `FastAPI` | High-performance async support for WebSocket telemetry. |
| **Real-time** | `WebSockets` + `Redis` | Low-latency bi-directional communication. |
| **Frontend** | `React` + `Vite` | Modern, responsive UI with efficient state mapping. |
| **Charts** | `Recharts` | Streaming visualization for time-series sensor data. |
| **Database** | `PostgreSQL` | Robust relational modeling for tasks and logs. |
| **Docker** | `Compose` | Reproducible deployment across Cloud and Edge (Jetson). |

## 👷 Construction Specific Features

- **Site Intelligent Map**: SVG-based grid showing real-time positions in site coordinates (meters).
- **Multi-Trade Support**: Simulated task types include `SURVEY`, `DRILL`, `POUR`, and `INSPECT`.
- **Fault Detection**: Automated alerts when robots enter `FAULT` state or battery drops below 15%.
- **Remote Control**: Operators can dispatch `STOP`, `MOVE`, and `HOME` commands directly to the field units.

## 🎤 Interviewer Notes

This project demonstrates proficiency in:
- **Systems Thinking**: Using Redis to decouple telemetry ingest from the UI broadcast loop.
- **Async Python**: Managing multiple concurrent robot connections gracefully.
- **Frontend Excellence**: Building a "premium" dashboard that handles high-frequency data updates.
- **Docker Proficiency**: Multi-container orchestration with health checks and network isolation.
