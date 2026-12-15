# Booking & Ticketing System

A concurrency-safe event booking and seat reservation API built with FastAPI and SQLAlchemy, preventing double-booking via database-level unique constraints.

## Features
- Event creation with venue, capacity, and schedule
- Real-time seat availability lookup
- Atomic seat reservation preventing double-booking (`409 Conflict` on race conditions)
- Booking cancellation to release seats
- Interactive OpenAPI / Swagger documentation at `/docs`

## Tech Stack
- Python 3.12+
- FastAPI & Uvicorn
- SQLAlchemy (SQLite) & Pytest

## Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

## Quick Start

### Docker
```bash
docker compose up --build
```

### Local (Windows / Linux)
Run `run.bat` on Windows, or execute:
```bash
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8003 --reload
```

## Running Tests
```bash
pytest -v
```

## API Examples (cURL)

Create Event:
```bash
curl -X POST http://127.0.0.1:8003/events \
  -H "Content-Type: application/json" \
  -d '{"title":"Tech Conf","venue":"Hall A","total_seats":50,"starts_at":"2026-12-30T18:00:00Z"}'
```

Book a Seat:
```bash
curl -X POST http://127.0.0.1:8003/bookings \
  -H "Content-Type: application/json" \
  -d '{"event_id":1,"seat_number":5,"customer_name":"Ali","customer_email":"ali@example.com"}'
```
