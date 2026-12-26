/* Sign in, create an account, and change the health profile. */

import { action, api, field, form, h, notify, options, state } from "./core.js";
import { tr } from "./language.js";
import { go } from "./main.js";

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

async function signedIn(user) {
  state.user = user;
  state.facts.first_start = false;
  go(user.role === "admin" ? "#/admin" : user.role === "doctor" ? "#/appointments" : "#/");
}

export function signInPage() {
  if (state.facts.first_start) return registerPage();
  return h("div", { class: "stack wide" },
    h("h1", {}, tr("Sign in")),
    form(tr("Sign in"), async (e) => signedIn(await api("login", { email: e.email.value, password: e.password.value })),
      field(tr("Email"), h("input", { name: "email", type: "email", autocomplete: "email", required: true })),
      field(tr("Password"), h("input", { name: "password", type: "password", autocomplete: "current-password", required: true }))),
    h("p", {}, tr("New here?"), " ", h("a", { href: "#/register" }, tr("Create an account")), "."));
}

export function registerPage() {
  const first = state.facts.first_start;
  const asDoctor = h("input", { type: "checkbox", name: "isDoctor" });
  const details = h("div", { class: "stack", hidden: true });
  asDoctor.addEventListener("change", () => {
    details.hidden = !asDoctor.checked;
    details.replaceChildren(...(asDoctor.checked ? doctorFields() : []));
  });
  return h("div", { class: "stack wide" },
    h("div", { class: "stack tight" },
      h("h1", {}, first ? "Create the administrator account" : tr("Create an account")),
      h("p", { class: "quiet" }, first
        ? "The first account manages the app: it approves doctors and sees the numbers. You can also use it as a patient."
        : tr("An account saves your checks and lets you book appointments."))),
    form(tr("Create account"), async (e) => signedIn(await api("register", {
      name: e.name.value, email: e.email.value, password: e.password.value, doctor: asDoctor.checked ? readDoctor(e) : null,
    })),
    field(tr("Full name"), h("input", { name: "name", autocomplete: "name", required: true, minlength: 2, maxlength: 80 })),
    field(tr("Email"), h("input", { name: "email", type: "email", autocomplete: "email", required: true })),
    field(tr("Password"), h("input", { name: "password", type: "password", autocomplete: "new-password", required: true, minlength: 8 }), tr("At least 8 characters.")),
    !first && h("label", { class: "tick" }, asDoctor, tr("I am a doctor")), details),
    !first && h("p", {}, tr("Already have an account?"), " ", h("a", { href: "#/signin" }, tr("Sign in")), "."));
}

function times(from, to) {
  const list = [];
  for (let half = from * 2; half <= to * 2; half += 1) list.push(`${String(Math.floor(half / 2)).padStart(2, "0")}:${half % 2 ? "30" : "00"}`);
  return list;
}

function doctorFields(doctor = { specialist: "", clinic: "", city: "", registration: "", days: [0, 1, 2, 3, 4, 5], start: "09:00", end: "17:00" }) {
  const select = (name, list, value) => h("select", { name, required: true, value }, options(list));
  return [
    field(tr("Type of doctor"), h("select", { name: "specialist", required: true, value: doctor.specialist }, options(Object.keys(state.facts.specialists), "Choose"))),
    field("Clinic or hospital", h("input", { name: "clinic", required: true, maxlength: 120, value: doctor.clinic })),
    field(tr("City"), h("input", { name: "city", required: true, maxlength: 80, value: doctor.city })),
    field("Medical registration number", h("input", { name: "registration", maxlength: 60, value: doctor.registration }), "The administrator checks it before patients can find you."),
    h("fieldset", {}, h("legend", {}, "Working days"), h("div", { class: "grid2" }, DAYS.map((day, index) =>
      h("label", { class: "tick" }, h("input", { type: "checkbox", name: "days", value: index, checked: doctor.days.includes(index) }), day)))),
    h("div", { class: "grid2" }, field("From", select("start", times(6, 22), doctor.start)), field("To", select("end", times(6, 22), doctor.end))),
  ];
}

function readDoctor(e) {
  const days = [...e.days].filter((box) => box.checked).map((box) => Number(box.value));
  if (!days.length) throw new Error("Choose at least one working day.");
  return { specialist: e.specialist.value, clinic: e.clinic.value, city: e.city.value, registration: e.registration.value, days, start: e.start.value, end: e.end.value };
}

export function accountPage() {
  const { user } = state;
  const text = (name, title, hint) => field(title, h("textarea", { name, maxlength: 500, value: user[name] }), hint);
  return h("div", { class: "stack wide" },
    h("div", { class: "row between" }, h("h1", {}, "My profile"),
      h("button", { type: "button", onclick: action(async () => { await api("logout", {}); state.user = null; state.result = null; state.answers = null; go("#/"); }) }, "Sign out")),
    h("p", { class: "quiet" }, user.role === "doctor" ? "Patients see your name and clinic." : "A doctor sees this profile only when you book an appointment with them."),
    form("Save profile", async (e) => {
      const year = e.birth_year.value;
      state.user = await api("me", {
        name: e.name.value, birth_year: year ? Number(year) : null, sex: e.sex.value,
        blood_group: e.blood_group.value, allergies: e.allergies.value, long_term: e.long_term.value,
      }, "PUT");
      notify("Profile saved.");
    },
    field(tr("Full name"), h("input", { name: "name", required: true, minlength: 2, maxlength: 80, value: user.name })),
    h("div", { class: "grid2" },
      field("Birth year", h("input", { name: "birth_year", type: "number", min: 1900, max: new Date().getFullYear(), value: user.birth_year ?? "" })),
      field("Sex", h("select", { name: "sex", value: user.sex }, options({ female: "Female", male: "Male", other: "Other" }, "Not given"))),
      field("Blood group", h("select", { name: "blood_group", value: user.blood_group }, options(["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], "Not known")))),
    text("allergies", "Allergies", "Medicines, food or anything else."),
    text("long_term", "Long-term conditions and medicines", "For example: diabetes, metformin.")),
    user.doctor && h("section", { class: "stack" }, h("h2", {}, "My clinic"),
      !user.doctor.approved && h("p", { class: "error" }, "Waiting for the administrator to approve you. Patients cannot find you yet."),
      form("Save clinic", async (e) => {
        state.user = await api("doctor", readDoctor(e), "PUT");
        notify("Clinic saved.");
        go("#/account");
      }, doctorFields(user.doctor))),
    user.role !== "admin" && deleteBox());
}

function deleteBox() {
  const box = h("section", { class: "stack" });
  const ask = h("button", { type: "button", class: "danger", onclick: () => box.replaceChildren(
    h("h2", {}, "Delete your account?"),
    h("p", {}, "This removes your profile, checks and appointments. It cannot be undone."),
    h("div", { class: "row" },
      h("button", { type: "button", class: "danger primary", onclick: action(async () => { await api("me", undefined, "DELETE"); state.user = null; go("#/"); notify("Your account was deleted."); }) }, "Delete my account"),
      h("button", { type: "button", onclick: () => box.replaceWith(deleteBox()) }, "Keep it"))) }, "Delete my account");
  box.append(h("div", {}, ask));
  return box;
}
