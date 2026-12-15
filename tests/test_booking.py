from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_prevent_double_booking():
    ev = client.post("/events", json={
        "title": "Tech Summit",
        "venue": "Main Hall",
        "total_seats": 10,
        "starts_at": "2026-12-30T18:00:00Z",
    })
    assert ev.status_code == 201
    event_id = ev.json()["id"]

    first = client.post("/bookings", json={
        "event_id": event_id,
        "seat_number": 3,
        "customer_name": "Ali",
        "customer_email": "ali@example.com",
    })
    assert first.status_code == 201

    duplicate = client.post("/bookings", json={
        "event_id": event_id,
        "seat_number": 3,
        "customer_name": "Omar",
        "customer_email": "omar@example.com",
    })
    assert duplicate.status_code == 409
