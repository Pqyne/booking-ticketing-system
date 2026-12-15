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
- SQLAlchemy (SQLite)

## Quick Start
Run `run.bat` on Windows, or execute:
```bash
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8003 --reload
```

## API Endpoints
- `GET /health` - Service health check
- `POST /events` - Create a new event
- `GET /events/{event_id}/availability` - Check available and booked seats
- `POST /bookings` - Reserve a specific seat
- `DELETE /bookings/{booking_id}` - Cancel a booking
