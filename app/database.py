"""The database: SQLite in one file, so nothing has to be installed."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import ForeignKey, Index, String, Text, create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker
from sqlalchemy.pool import StaticPool

DEFAULT_URL = f"sqlite:///{(Path(__file__).resolve().parent.parent / 'health.db').as_posix()}"


def now():
    return datetime.now(UTC).replace(tzinfo=None, microsecond=0)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(200), unique=True)
    password: Mapped[str] = mapped_column(String(300))
    role: Mapped[str] = mapped_column(String(10))  # patient, doctor or admin
    birth_year: Mapped[int | None]
    sex: Mapped[str] = mapped_column(String(10), default="")
    blood_group: Mapped[str] = mapped_column(String(5), default="")
    allergies: Mapped[str] = mapped_column(String(500), default="")
    long_term: Mapped[str] = mapped_column(String(500), default="")
    created: Mapped[datetime] = mapped_column(default=now)
    doctor: Mapped["Doctor | None"] = relationship(back_populates="user", cascade="all, delete-orphan")


class Login(Base):
    __tablename__ = "logins"
    token: Mapped[str] = mapped_column(String(64), primary_key=True)  # Only a hash of the real token
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    expires: Mapped[datetime]


class Doctor(Base):
    __tablename__ = "doctors"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    specialist: Mapped[str] = mapped_column(String(50))
    clinic: Mapped[str] = mapped_column(String(120), default="")
    city: Mapped[str] = mapped_column(String(80), default="")
    registration: Mapped[str] = mapped_column(String(60), default="")
    days: Mapped[str] = mapped_column(String(20), default="0,1,2,3,4,5")  # Monday is 0
    start: Mapped[str] = mapped_column(String(5), default="09:00")
    end: Mapped[str] = mapped_column(String(5), default="17:00")
    approved: Mapped[bool] = mapped_column(default=False)
    sample: Mapped[bool] = mapped_column(default=False)
    user: Mapped[User] = relationship(back_populates="doctor")


class Check(Base):
    __tablename__ = "checks"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created: Mapped[datetime] = mapped_column(default=now)
    answers: Mapped[str] = mapped_column(Text)
    result: Mapped[str] = mapped_column(Text)

    def load(self):
        return {"id": self.id, "created": self.created, **json.loads(self.answers), **json.loads(self.result)}


class Appointment(Base):
    __tablename__ = "appointments"
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id", ondelete="CASCADE"))
    check_id: Mapped[int | None] = mapped_column(ForeignKey("checks.id", ondelete="SET NULL"))
    time: Mapped[datetime]
    reason: Mapped[str] = mapped_column(String(500), default="")
    status: Mapped[str] = mapped_column(String(10), default="requested")  # requested, confirmed, cancelled, done
    notes: Mapped[str] = mapped_column(Text, default="")
    created: Mapped[datetime] = mapped_column(default=now)
    patient: Mapped[User] = relationship()
    doctor: Mapped[Doctor] = relationship()
    check: Mapped[Check | None] = relationship()


# The database itself refuses two active bookings for the same doctor or the same patient at one time.
ACTIVE = text("status IN ('requested', 'confirmed')")
Index("one_booking_per_slot", Appointment.doctor_id, Appointment.time, unique=True, sqlite_where=ACTIVE)
Index("one_booking_per_patient", Appointment.patient_id, Appointment.time, unique=True, sqlite_where=ACTIVE)


def open_database(url=None):
    """Create the tables if needed and return a function that opens a session."""
    url = url or os.environ.get("DATABASE_URL", DEFAULT_URL)
    options = {"poolclass": StaticPool} if url == "sqlite://" else {}
    engine = create_engine(url, connect_args={"check_same_thread": False}, **options)

    @event.listens_for(engine, "connect")
    def turn_on_links(connection, _):
        connection.execute("PRAGMA foreign_keys = ON")

    Base.metadata.create_all(engine)
    return sessionmaker(engine, class_=Session, expire_on_commit=False)
