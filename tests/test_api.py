from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

DOCTOR = {"specialist": "Dermatologist", "clinic": "Skin Clinic", "city": "Hyderabad", "registration": "TS-1", "days": list(range(7))}


@pytest.fixture
def clinic(join):
    admin, doctor, patient = join("Admin"), join("Doctor One", DOCTOR), join("Patient One")
    doctor_id = doctor.user["doctor"]["id"]
    assert admin.patch(f"/api/admin/doctors/{doctor_id}", json={"approved": True}).status_code == 200
    slot = patient.get(f"/api/doctors/{doctor_id}/slots").json()[-1]["times"][0]
    return admin, doctor, patient, doctor_id, slot


def test_first_account_is_admin_and_the_next_is_not(join):
    assert join("Admin").user["role"] == "admin"
    patient = join("Patient One")
    assert patient.user["role"] == "patient"
    assert patient.get("/api/admin").status_code == 403


def test_sign_in_and_out(join, visitor):
    join("Admin")
    assert visitor.get("/api/me").status_code == 401
    assert visitor.post("/api/login", json={"email": "admin@example.com", "password": "wrong"}).status_code == 401
    assert visitor.post("/api/login", json={"email": "ADMIN@example.com", "password": "long enough"}).status_code == 200
    assert "password" not in visitor.get("/api/me").json()
    old = visitor.cookies["login"]
    assert visitor.post("/api/logout").status_code == 204
    visitor.cookies.set("login", old)
    assert visitor.get("/api/me").status_code == 401


def test_password_guessing_is_stopped(join, visitor):
    join("Admin")
    codes = [visitor.post("/api/login", json={"email": "admin@example.com", "password": "no"}).status_code for _ in range(6)]
    assert codes == [401] * 5 + [429]


@pytest.mark.parametrize("change", [{"email": "x"}, {"password": "short"}, {"name": ""}, {"role": "admin"}])
def test_bad_registration(visitor, change):
    data = {"name": "Some One", "email": "a@example.com", "password": "long enough", **change}
    assert visitor.post("/api/register", json=data).status_code == 422


def test_same_email_twice(join, visitor):
    join("Admin")
    data = {"name": "Other", "email": "Admin@example.com", "password": "long enough"}
    assert visitor.post("/api/register", json=data).status_code == 409


def test_other_websites_and_hosts_are_refused(app, visitor):
    assert visitor.post("/api/read", json={"text": "fever"}, headers={"Origin": "http://evil.example"}).status_code == 403
    assert visitor.post("/api/read", json={"text": "fever"}, headers={"Origin": "http://127.0.0.1"}).status_code == 200
    assert TestClient(app, base_url="http://evil.example").get("/api/facts").status_code == 400


def test_check_is_saved_only_when_signed_in(join, visitor):
    answers = {"symptoms": ["fever", "headache"], "absent": ["cough"], "age": 30}
    assert visitor.post("/api/check", json=answers).json()["id"] is None
    one, two = join("Admin"), join("Patient One")
    saved = one.post("/api/check", json=answers).json()
    assert [row["id"] for row in one.get("/api/checks").json()] == [saved["id"]]
    assert two.get("/api/checks").json() == []
    assert two.get(f"/api/checks/{saved['id']}").status_code == 404
    assert two.delete(f"/api/checks/{saved['id']}").status_code == 404
    assert one.delete(f"/api/checks/{saved['id']}").status_code == 204


def test_check_needs_known_symptoms(visitor):
    assert visitor.post("/api/check", json={"symptoms": []}).status_code == 422
    assert visitor.post("/api/check", json={"symptoms": ["nonsense"]}).status_code == 422
    assert visitor.post("/api/question", json={"symptoms": ["fever"]}).json()["key"]


def test_no_more_questions_after_a_danger_sign(visitor):
    assert visitor.post("/api/question", json={"symptoms": ["chest_pain"]}).json() == {"key": None, "emergency": True}


def test_doctor_is_hidden_until_approved(join, visitor):
    admin, doctor = join("Admin"), join("Doctor One", DOCTOR)
    doctor_id = doctor.user["doctor"]["id"]
    assert visitor.get("/api/doctors").json() == []
    assert visitor.get(f"/api/doctors/{doctor_id}/slots").status_code == 404
    admin.patch(f"/api/admin/doctors/{doctor_id}", json={"approved": True})
    assert [d["name"] for d in visitor.get("/api/doctors?specialist=Dermatologist&city=hyder").json()] == ["Doctor One"]
    assert visitor.get("/api/doctors?specialist=Dentist").json() == []
    assert visitor.get("/api/doctors?city=%25").json() == []
    changed = doctor.put("/api/doctor", json={**DOCTOR, "specialist": "Cardiologist"}).json()
    assert changed["doctor"]["approved"] is False


def test_visit_from_booking_to_done(clinic):
    _, doctor, patient, doctor_id, slot = clinic
    check = patient.post("/api/check", json={"symptoms": ["itching", "skin_rash"]}).json()
    booking = {"doctor_id": doctor_id, "time": slot, "reason": "Rash", "check_id": check["id"]}
    visit = patient.post("/api/appointments", json=booking).json()
    assert visit["status"] == "requested"
    address = f"/api/appointments/{visit['id']}"
    seen = doctor.get("/api/appointments").json()[0]
    assert seen["patient"]["name"] == "Patient One"
    assert seen["check"]["symptoms"] == ["itching", "skin_rash"]
    assert patient.patch(address, json={"status": "confirmed"}).status_code == 400
    assert patient.patch(address, json={"notes": "x"}).status_code == 403
    assert doctor.patch(address, json={"status": "confirmed"}).status_code == 200
    assert doctor.patch(address, json={"notes": "Use the cream", "status": "done"}).status_code == 200
    assert patient.get("/api/appointments").json()[0]["notes"] == "Use the cream"
    assert patient.patch(address, json={"status": "cancelled"}).status_code == 400


def test_a_time_is_given_only_once_and_is_free_after_cancelling(clinic, join):
    _, _, patient, doctor_id, slot = clinic
    other = join("Patient Two")
    booking = {"doctor_id": doctor_id, "time": slot}
    visit = patient.post("/api/appointments", json=booking).json()
    assert other.post("/api/appointments", json=booking).status_code == 409
    assert other.get("/api/appointments").json() == []
    assert other.patch(f"/api/appointments/{visit['id']}", json={"status": "cancelled"}).status_code == 404
    patient.patch(f"/api/appointments/{visit['id']}", json={"status": "cancelled"})
    assert other.post("/api/appointments", json=booking).status_code == 201


def test_bad_bookings(clinic, join):
    _, doctor, patient, doctor_id, slot = clinic
    past = (datetime.now() - timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0).isoformat()
    odd = slot[:14] + "07:00"
    for time in (past, odd, "2099-01-01T10:00:00"):
        assert patient.post("/api/appointments", json={"doctor_id": doctor_id, "time": time}).status_code == 409
    assert doctor.post("/api/appointments", json={"doctor_id": doctor_id, "time": slot}).status_code == 400
    strange = join("Patient Two").post("/api/check", json={"symptoms": ["fever"]}).json()["id"]
    assert patient.post("/api/appointments", json={"doctor_id": doctor_id, "time": slot, "check_id": strange}).status_code == 404


def test_sample_doctors(join, visitor):
    admin, patient = join("Admin"), join("Patient One")
    assert patient.post("/api/admin/samples").status_code == 403
    admin.post("/api/admin/samples")
    admin.post("/api/admin/samples")
    samples = patient.get("/api/doctors").json()
    assert len(samples) == len(visitor.get("/api/facts").json()["specialists"])
    assert all(doctor["sample"] and doctor["name"].startswith("Sample") for doctor in samples)
    assert visitor.post("/api/login", json={"email": "sample0@example.invalid", "password": ""}).status_code == 401
    slot = patient.get(f"/api/doctors/{samples[0]['id']}/slots").json()[0]["times"][0]
    visit = patient.post("/api/appointments", json={"doctor_id": samples[0]["id"], "time": slot}).json()
    assert admin.patch(f"/api/appointments/{visit['id']}", json={"status": "confirmed"}).status_code == 200
    assert admin.delete("/api/admin/samples").status_code == 204
    assert patient.get("/api/appointments").json() == []


def test_profile_and_deleting_an_account(join):
    admin, patient = join("Admin"), join("Patient One")
    assert patient.put("/api/me", json={"name": "New Name", "birth_year": 2000, "sex": "female"}).json()["birth_year"] == 2000
    assert patient.put("/api/me", json={"name": "New Name", "birth_year": 2999}).status_code == 422
    patient.post("/api/check", json={"symptoms": ["fever"]})
    assert patient.delete("/api/me").status_code == 204
    assert patient.get("/api/me").status_code == 401
    assert admin.get("/api/admin").json()["checks"] == 0
    assert admin.delete("/api/me").status_code == 400


def test_page_has_a_strict_policy(visitor):
    page = visitor.get("/")
    assert page.status_code == 200
    assert "default-src 'self'" in page.headers["content-security-policy"]
