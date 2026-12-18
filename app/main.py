from datetime import datetime, timezone
import os

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint, create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./booking.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    venue = Column(String, nullable=False)
    total_seats = Column(Integer, nullable=False)
    starts_at = Column(DateTime, nullable=False)


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (UniqueConstraint("event_id", "seat_number", name="uq_event_seat"),)

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    seat_number = Column(Integer, nullable=False)
    customer_name = Column(String, nullable=False)
    customer_email = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class EventCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    venue: str = Field(min_length=2, max_length=120)
    total_seats: int = Field(gt=0, le=10000)
    starts_at: datetime


class BookingCreate(BaseModel):
    event_id: int
    seat_number: int = Field(gt=0)
    customer_name: str = Field(min_length=2, max_length=100)
    customer_email: str


app = FastAPI(title="Booking & Ticketing System", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok", "service": "booking-ticketing-system"}


@app.post("/events", status_code=status.HTTP_201_CREATED)
def create_event(body: EventCreate, db: Session = Depends(get_db)):
    event = Event(**body.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@app.get("/events/{event_id}/availability")
def event_availability(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    booked = {b.seat_number for b in db.query(Booking).filter(Booking.event_id == event_id).all()}
    available = [s for s in range(1, event.total_seats + 1) if s not in booked]
    return {
        "event_id": event.id,
        "title": event.title,
        "total_seats": event.total_seats,
        "booked_count": len(booked),
        "available_seats": available,
    }


@app.post("/bookings", status_code=status.HTTP_201_CREATED)
def book_seat(body: BookingCreate, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == body.event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    if body.seat_number > event.total_seats:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Seat number exceeds event capacity")

    booking = Booking(**body.model_dump())
    db.add(booking)
    try:
        db.commit()
        db.refresh(booking)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Seat {body.seat_number} is already booked",
        )
    return booking


@app.delete("/bookings/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    db.delete(booking)
    db.commit()
