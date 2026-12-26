"""The web server: pages, accounts, symptom checks, doctors and appointments."""

import json
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

from fastapi import Cookie, Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import checker
from app.conditions import CONDITIONS, SPECIALISTS
from app.database import Appointment, Check, Doctor, Login, User, now, open_database
from app.reader import LANGUAGES, read_text
from app.security import UNKNOWN_USER, Throttle, check_password, hash_password, hash_token, new_token
from app.symptoms import AREAS, SYMPTOMS

HERE = Path(__file__).resolve().parent
LOGIN_DAYS = 14
SLOT = timedelta(minutes=30)
BOOK_AHEAD_DAYS = 30
METRICS = json.loads((HERE / "metrics.json").read_text(encoding="utf-8"))
SymptomKey = Annotated[str, Field(max_length=40)]
Clock = Annotated[str, Field(pattern=r"^([01]\d|2[0-3]):(00|30)$")]


class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class Profile(Input):
    name: str = Field(min_length=2, max_length=80)
    birth_year: int | None = Field(None, ge=1900)
    sex: Literal["", "female", "male", "other"] = ""
    blood_group: Literal["", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"] = ""
    allergies: str = Field("", max_length=500)
    long_term: str = Field("", max_length=500)

    @field_validator("birth_year")
    @classmethod
    def not_in_future(cls, year):
        if year and year > date.today().year:
            raise ValueError("The birth year is in the future.")
        return year


class DoctorDetails(Input):
    specialist: str
    clinic: str = Field(min_length=2, max_length=120)
    city: str = Field(min_length=2, max_length=80)
    registration: str = Field("", max_length=60)
    days: list[Annotated[int, Field(ge=0, le=6)]] = Field([0, 1, 2, 3, 4, 5], min_length=1, max_length=7)
    start: Clock = "09:00"
    end: Clock = "17:00"

    @field_validator("specialist")
    @classmethod
    def known(cls, value):
        if value not in SPECIALISTS:
            raise ValueError("Choose a type of doctor from the list.")
        return value

    @field_validator("end")
    @classmethod
    def after_start(cls, value, info):
        if value <= info.data.get("start", ""):
            raise ValueError("The closing time must be after the opening time.")
        return value


class Register(Input):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=200)
    doctor: DoctorDetails | None = None


class Credentials(Input):
    email: str = Field(max_length=200)
    password: str = Field(max_length=200)


class Text(Input):
    text: str = Field(min_length=1, max_length=1000)


class Answers(Input):
    symptoms: list[SymptomKey] = Field([], max_length=40)
    absent: list[SymptomKey] = Field([], max_length=40)
    skipped: list[SymptomKey] = Field([], max_length=40)
    extra: list[Literal["unconscious", "heavy_bleeding", "head_injury", "bite_poison", "self_harm"]] = Field([], max_length=5)
    age: int | None = Field(None, ge=0, le=120)
    days: int | None = Field(None, ge=0, le=3650)

    @field_validator("symptoms", "absent", "skipped")
    @classmethod
    def known(cls, keys):
        if set(keys) - set(SYMPTOMS):
            raise ValueError("Unknown symptom.")
        return list(dict.fromkeys(keys))


class Booking(Input):
    doctor_id: int
    time: datetime
    reason: str = Field("", max_length=500)
    check_id: int | None = None


class Change(Input):
    status: Literal["confirmed", "cancelled", "done"] | None = None
    notes: str | None = Field(None, max_length=4000)


class Approval(Input):
    approved: bool


def create_app(database_url=None):
    app = FastAPI(title="Disease Prediction System", docs_url=None, redoc_url=None, openapi_url=None)
    sessions = open_database(database_url)
    throttle = Throttle()
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])

    @app.middleware("http")
    async def protect(request: Request, call_next):
        # Another website that is open in the browser must not be able to send changes to this app.
        origin = request.headers.get("origin")
        if request.method not in ("GET", "HEAD") and origin and urlsplit(origin).netloc != request.headers.get("host"):
            return JSONResponse({"detail": "This request came from another website."}, 403)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api/") else "no-cache"
        return response

    @app.exception_handler(RequestValidationError)
    async def explain(_, error):
        first = error.errors()[0]
        field = next((str(part) for part in reversed(first["loc"]) if isinstance(part, str)), "")
        messages = {
            "email": "Enter a valid email address.",
            "password": "The password needs at least 8 characters.",
            "name": "Enter your full name.",
            "clinic": "Enter the name of the clinic or hospital.",
            "city": "Enter the city.",
        }
        text = messages.get(field) or first["msg"].removeprefix("Value error, ")
        return JSONResponse({"detail": text, "field": field}, 422)

    def database():
        with sessions() as db:
            yield db

    Db = Annotated[Session, Depends(database)]

    def current_user(db: Db, login: Annotated[str | None, Cookie()] = None):
        found = db.get(Login, hash_token(login)) if login else None
        if not found or found.expires < now():
            raise HTTPException(401, "Please sign in.")
        return db.get(User, found.user_id)

    Me = Annotated[User, Depends(current_user)]

    def admin_user(user: Me):
        if user.role != "admin":
            raise HTTPException(403, "Only the administrator can do this.")
        return user

    Admin = Annotated[User, Depends(admin_user)]

    # Accounts

    def start_login(db, response, user):
        db.execute(delete(Login).where(Login.expires < now()))
        token, hashed = new_token()
        db.add(Login(token=hashed, user_id=user.id, expires=now() + timedelta(days=LOGIN_DAYS)))
        db.commit()
        response.set_cookie("login", token, max_age=LOGIN_DAYS * 86400, httponly=True, samesite="strict")

    def show_user(user):
        fields = ("id", "name", "email", "role", "birth_year", "sex", "blood_group", "allergies", "long_term")
        return {**{f: getattr(user, f) for f in fields}, "doctor": show_doctor(user.doctor) if user.doctor else None}

    def show_doctor(doctor):
        fields = ("id", "specialist", "clinic", "city", "registration", "start", "end", "approved", "sample")
        return {
            **{f: getattr(doctor, f) for f in fields},
            "name": doctor.user.name,
            "days": [int(day) for day in doctor.days.split(",")],
        }

    def fill_doctor(doctor, details):
        for field, value in details.model_dump(exclude={"days"}).items():
            setattr(doctor, field, value)
        doctor.days = ",".join(str(day) for day in sorted(set(details.days)))
        return doctor

    @app.post("/api/register", status_code=201)
    def register(data: Register, db: Db, response: Response):
        email = data.email.lower()
        if db.scalar(select(User).where(User.email == email)):
            raise HTTPException(409, "There is already an account with this email. Sign in instead.")
        # The first account on this computer runs the app.
        first = not db.scalar(select(func.count(User.id)))
        role = "admin" if first else "doctor" if data.doctor else "patient"
        user = User(name=data.name, email=email, password=hash_password(data.password), role=role)
        if role == "doctor":
            user.doctor = fill_doctor(Doctor(), data.doctor)
        db.add(user)
        try:
            db.commit()
        except IntegrityError as error:
            raise HTTPException(409, "There is already an account with this email. Sign in instead.") from error
        start_login(db, response, user)
        return show_user(user)

    @app.post("/api/login")
    def sign_in(data: Credentials, db: Db, response: Response):
        email = data.email.lower()
        if throttle.blocked(email):
            raise HTTPException(429, "Too many wrong tries. Wait five minutes and try again.")
        user = db.scalar(select(User).where(User.email == email))
        if not check_password(data.password, user.password if user else UNKNOWN_USER) or not user:
            throttle.fail(email)
            raise HTTPException(401, "The email or the password is wrong.")
        throttle.clear(email)
        start_login(db, response, user)
        return show_user(user)

    @app.post("/api/logout", status_code=204)
    def sign_out(db: Db, response: Response, login: Annotated[str | None, Cookie()] = None):
        if login:
            db.execute(delete(Login).where(Login.token == hash_token(login)))
            db.commit()
        response.delete_cookie("login")

    @app.get("/api/me")
    def me(user: Me):
        return show_user(user)

    @app.put("/api/me")
    def change_me(data: Profile, user: Me, db: Db):
        for field, value in data.model_dump().items():
            setattr(user, field, value)
        db.commit()
        return show_user(user)

    @app.delete("/api/me", status_code=204)
    def delete_me(user: Me, db: Db, response: Response):
        if user.role == "admin":
            raise HTTPException(400, "The administrator account cannot be deleted.")
        db.delete(user)
        db.commit()
        response.delete_cookie("login")

    # Symptom checks. They also work without an account, but then nothing is saved.

    @app.get("/api/facts")
    def facts(db: Db):
        return {
            "areas": AREAS,
            "symptoms": [{"key": k, "label": s.label, "area": s.area, "words": s.words} for k, s in SYMPTOMS.items()],
            "extra": checker.EXTRA_SIGNS,
            "specialists": SPECIALISTS,
            "conditions": [
                {"key": k, "name": c.name, "specialist": c.specialist, "urgency": c.urgency, "about": c.about, "advice": c.advice}
                for k, c in sorted(CONDITIONS.items(), key=lambda item: item[1].name.lower())
            ],
            "languages": LANGUAGES,
            "metrics": METRICS,
            "first_start": not db.scalar(select(func.count(User.id))),
        }

    @app.post("/api/read")
    def read(data: Text):
        present, absent = read_text(data.text)
        return {"present": present, "absent": absent}

    @app.post("/api/question")
    def question(data: Answers):
        if not data.symptoms:
            return {"key": None, "emergency": False}
        # Someone with a danger sign should see the warning at once, not more questions.
        if checker.check(data.symptoms, data.absent, data.extra, data.age, data.days)["urgency"] == "emergency":
            return {"key": None, "emergency": True}
        return {"key": checker.predictor.next_question(data.symptoms, data.absent, data.skipped), "emergency": False}

    @app.post("/api/check")
    def run_check(data: Answers, db: Db, login: Annotated[str | None, Cookie()] = None):
        if not data.symptoms and not data.extra:
            raise HTTPException(422, "Choose at least one symptom.")
        result = checker.check(data.symptoms, data.absent, data.extra, data.age, data.days)
        found = db.get(Login, hash_token(login)) if login else None
        saved = None
        if found and found.expires >= now():
            answers = data.model_dump(exclude={"skipped"})
            saved = Check(user_id=found.user_id, answers=json.dumps(answers), result=json.dumps(result))
            db.add(saved)
            db.commit()
        return {"id": saved.id if saved else None, "created": saved.created if saved else now(), **data.model_dump(), **result}

    @app.get("/api/checks")
    def checks(user: Me, db: Db):
        rows = db.scalars(select(Check).where(Check.user_id == user.id).order_by(Check.id.desc()).limit(100))
        return [row.load() for row in rows]

    @app.get("/api/checks/{check_id}")
    def one_check(check_id: int, user: Me, db: Db):
        found = db.get(Check, check_id)
        if not found or found.user_id != user.id:
            raise HTTPException(404, "This check was not found.")
        return found.load()

    @app.delete("/api/checks/{check_id}", status_code=204)
    def delete_check(check_id: int, user: Me, db: Db):
        found = db.get(Check, check_id)
        if not found or found.user_id != user.id:
            raise HTTPException(404, "This check was not found.")
        db.delete(found)
        db.commit()

    # Doctors and appointments

    @app.get("/api/doctors")
    def doctors(db: Db, specialist: str = "", city: str = ""):
        query = select(Doctor).join(User).where(Doctor.approved).order_by(User.name)
        if specialist:
            query = query.where(Doctor.specialist == specialist)
        if city.strip():
            query = query.where(func.lower(Doctor.city).contains(city.strip().lower(), autoescape=True))
        return [show_doctor(doctor) for doctor in db.scalars(query)]

    @app.put("/api/doctor")
    def change_doctor(data: DoctorDetails, user: Me, db: Db):
        if not user.doctor:
            raise HTTPException(403, "Only doctors can do this.")
        # A new speciality or registration number has to be checked again.
        if (data.specialist, data.registration) != (user.doctor.specialist, user.doctor.registration):
            user.doctor.approved = False
        fill_doctor(user.doctor, data)
        db.commit()
        return show_user(user)

    def bookable(db, doctor_id):
        doctor = db.get(Doctor, doctor_id)
        if not doctor or not doctor.approved:
            raise HTTPException(404, "This doctor was not found.")
        return doctor

    def free_slots(db, doctor, day):
        if str(day.weekday()) not in doctor.days.split(","):
            return []
        first, last = (datetime.combine(day, time.fromisoformat(clock)) for clock in (doctor.start, doctor.end))
        taken = set(db.scalars(select(Appointment.time).where(
            Appointment.doctor_id == doctor.id, Appointment.time >= first, Appointment.time < last,
            Appointment.status.in_(("requested", "confirmed")),
        )))
        slots, moment = [], first
        while moment + SLOT <= last:
            if moment > datetime.now() and moment not in taken:
                slots.append(moment)
            moment += SLOT
        return slots

    @app.get("/api/doctors/{doctor_id}/slots")
    def slots(doctor_id: int, db: Db):
        """The next seven days that still have a free time."""
        doctor, days = bookable(db, doctor_id), []
        for offset in range(BOOK_AHEAD_DAYS):
            day = date.today() + timedelta(days=offset)
            if free := free_slots(db, doctor, day):
                days.append({"day": day, "times": free})
            if len(days) == 7:
                break
        return days

    def show_appointment(item, user):
        shared = item.check.load() if item.check else None
        return {
            "id": item.id, "time": item.time, "reason": item.reason, "status": item.status, "notes": item.notes,
            "doctor": show_doctor(item.doctor),
            "patient": {
                f: getattr(item.patient, f) for f in ("name", "birth_year", "sex", "blood_group", "allergies", "long_term")
            },
            "check": shared,
            "role": "patient" if item.patient_id == user.id else "doctor",
        }

    @app.post("/api/appointments", status_code=201)
    def book(data: Booking, user: Me, db: Db):
        doctor = bookable(db, data.doctor_id)
        if doctor.user_id == user.id:
            raise HTTPException(400, "You cannot book a visit with yourself.")
        moment = data.time.replace(tzinfo=None)
        if moment.date() > date.today() + timedelta(days=BOOK_AHEAD_DAYS) or moment not in free_slots(db, doctor, moment.date()):
            raise HTTPException(409, "This time is not free any more. Choose another one.")
        if data.check_id is not None:
            shared = db.get(Check, data.check_id)
            if not shared or shared.user_id != user.id:
                raise HTTPException(404, "This check was not found.")
        item = Appointment(
            patient_id=user.id, doctor_id=doctor.id, time=moment, reason=data.reason, check_id=data.check_id
        )
        db.add(item)
        try:
            db.commit()
        except IntegrityError as error:
            db.rollback()
            raise HTTPException(409, "This time is taken, or you already have a visit then. Choose another one.") from error
        return show_appointment(item, user)

    @app.get("/api/appointments")
    def appointments(user: Me, db: Db):
        query = select(Appointment).order_by(Appointment.time.desc()).limit(200)
        if user.role != "admin":
            own = Appointment.patient_id == user.id
            query = query.where(own | (Appointment.doctor_id == user.doctor.id) if user.doctor else own)
        else:
            # The administrator answers for the sample doctors, because nobody signs in as them.
            query = query.join(Doctor).where((Appointment.patient_id == user.id) | Doctor.sample)
        return [show_appointment(item, user) for item in db.scalars(query)]

    @app.patch("/api/appointments/{appointment_id}")
    def change_appointment(appointment_id: int, data: Change, user: Me, db: Db):
        item = db.get(Appointment, appointment_id)
        treats = item and (item.doctor.user_id == user.id or (user.role == "admin" and item.doctor.sample))
        if not item or not (treats or item.patient_id == user.id):
            raise HTTPException(404, "This appointment was not found.")
        if data.notes is not None:
            if not treats:
                raise HTTPException(403, "Only the doctor can write notes.")
            item.notes = data.notes
        if data.status:
            allowed = {
                "requested": {"confirmed", "cancelled"} if treats else {"cancelled"},
                "confirmed": {"done", "cancelled"} if treats else {"cancelled"},
            }.get(item.status, set())
            if data.status not in allowed:
                raise HTTPException(400, "This appointment cannot be changed like that.")
            item.status = data.status
        db.commit()
        return show_appointment(item, user)

    # Administration

    @app.get("/api/admin")
    def overview(_: Admin, db: Db):
        def count(model, *where):
            return db.scalar(select(func.count()).select_from(model).where(*where))

        return {
            "patients": count(User, User.role == "patient"),
            "doctors": count(Doctor, Doctor.approved),
            "checks": count(Check),
            "appointments": count(Appointment),
            "samples": count(Doctor, Doctor.sample),
            "list": [
                {**show_doctor(d), "email": d.user.email} for d in db.scalars(select(Doctor).order_by(Doctor.approved, Doctor.id))
            ],
        }

    @app.patch("/api/admin/doctors/{doctor_id}")
    def approve(doctor_id: int, data: Approval, _: Admin, db: Db):
        doctor = db.get(Doctor, doctor_id)
        if not doctor:
            raise HTTPException(404, "This doctor was not found.")
        doctor.approved = data.approved
        db.commit()
        return show_doctor(doctor)

    @app.post("/api/admin/samples", status_code=204)
    def add_samples(_: Admin, db: Db):
        """One clearly marked sample doctor for each speciality, to try out booking. Nobody can sign in as them."""
        present = set(db.scalars(select(Doctor.specialist).where(Doctor.sample)))
        for number, specialist in enumerate(SPECIALISTS):
            if specialist not in present:
                user = User(name=f"Sample {specialist}", email=f"sample{number}@example.invalid", password="$", role="doctor")
                user.doctor = Doctor(specialist=specialist, clinic="Sample clinic", city="Sample city", approved=True, sample=True)
                db.add(user)
        db.commit()

    @app.delete("/api/admin/samples", status_code=204)
    def remove_samples(_: Admin, db: Db):
        for doctor in db.scalars(select(Doctor).where(Doctor.sample)).all():
            db.delete(doctor.user)
        db.commit()

    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    @app.get("/")
    def page():
        return FileResponse(HERE / "static/index.html")

    return app
