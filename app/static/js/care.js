/* Find a doctor, book a visit, and follow appointments. */

import { action, api, clock, empty, field, form, h, mapsLink, notify, options, state, visitDate } from "./core.js";
import { go } from "./main.js";
import { resultView } from "./result.js";

const STATUS = { requested: "Waiting for the doctor", confirmed: "Confirmed", cancelled: "Cancelled", done: "Done" };

export async function doctorsPage(params) {
  const specialist = h("select", { name: "specialist", value: params.get("specialist") ?? "" }, options(Object.keys(state.facts.specialists), "All types"));
  const city = h("input", { name: "city", value: params.get("city") ?? "", autocomplete: "address-level2" });
  const check = params.get("check");
  const list = await api(`doctors?${new URLSearchParams({ specialist: specialist.value, city: city.value })}`);
  return h("div", { class: "stack wide" },
    h("h1", {}, "Find a doctor"),
    h("form", {
      class: "grid2", onsubmit: (event) => {
        event.preventDefault();
        go(`#/doctors?${new URLSearchParams({ specialist: specialist.value, city: city.value, ...(check && { check }) })}`);
      },
    }, field("Type of doctor", specialist), field("City", city), h("div", { class: "field" }, h("span", { "aria-hidden": "true" }, "\u00a0"), h("button", { class: "primary" }, "Search"))),
    specialist.value && h("p", { class: "quiet" }, state.facts.specialists[specialist.value]),
    list.length
      ? h("ul", { class: "list" }, list.map((doctor) => doctorItem(doctor, check)))
      : empty("No doctor in this app yet", "Doctors appear here after they register and the administrator approves them. You can still find a real clinic on the map."),
    h("p", {}, h("a", { target: "_blank", rel: "noreferrer", href: mapsLink(specialist.value || "doctor", city.value) }, `Search Google Maps for ${specialist.value ? `a ${specialist.value.toLowerCase()}` : "doctors"} ${city.value ? `in ${city.value}` : "near me"}`)));
}

function doctorItem(doctor, check) {
  const area = h("div");
  return h("li", {},
    h("div", { class: "row between" },
      h("div", { class: "stack tight" }, h("h2", {}, doctor.name),
        h("p", {}, `${doctor.specialist}, ${doctor.clinic}, ${doctor.city}`),
        doctor.sample && h("p", { class: "quiet small" }, "Not a real doctor. Only for trying out the app.")),
      h("button", {
        type: "button", onclick: action(async () => {
          if (!state.user) { notify("Sign in first, then you can book."); return go("#/signin"); }
          area.replaceChildren(area.firstChild ? "" : await bookingForm(doctor, check));
        }),
      }, "See free times")), area);
}

async function bookingForm(doctor, check) {
  const days = await api(`doctors/${doctor.id}/slots`);
  if (!days.length) return h("p", {}, "This doctor has no free time in the next 30 days.");
  let chosen = null;
  const times = h("div", { class: "times", role: "group", "aria-label": "Free times" });
  const day = h("select", { name: "day" }, days.map((item) => h("option", { value: item.day },
    new Date(`${item.day}T00:00`).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long" }))));
  const draw = () => {
    chosen = null;
    times.replaceChildren(...days.find((item) => item.day === day.value).times.map((time) => h("button", {
      type: "button", class: "chip num", "aria-pressed": "false",
      onclick: (event) => {
        chosen = time;
        for (const button of times.children) button.setAttribute("aria-pressed", String(button === event.currentTarget));
      },
    }, clock(time))));
  };
  day.addEventListener("change", draw);
  draw();
  const share = check && h("label", { class: "tick" }, h("input", { type: "checkbox", name: "share", checked: true }), "Send my symptom check to the doctor");
  return form("Book this visit", async (e) => {
    if (!chosen) throw new Error("Choose a time first.");
    await api("appointments", { doctor_id: doctor.id, time: chosen, reason: e.reason.value, check_id: check && e.share.checked ? Number(check) : null });
    notify("Your visit is booked. The doctor still has to confirm it.");
    go("#/appointments");
  }, field("Day", day), times, field("Reason for the visit", h("input", { name: "reason", maxlength: 500 }), "Optional."), share);
}

export async function appointmentsPage() {
  const list = await api("appointments");
  const now = new Date();
  const open = list.filter((item) => ["requested", "confirmed"].includes(item.status)).reverse();
  const past = list.filter((item) => !open.includes(item));
  const section = (title, items) => items.length ? h("section", { class: "stack" }, h("h2", {}, title), h("ul", { class: "list" }, items.map((item) => appointmentItem(item, now)))) : null;
  return h("div", { class: "stack wide" }, h("h1", {}, "Appointments"),
    list.length ? [section("Open", open), section("Finished or cancelled", past)]
      : state.user.doctor ? empty("No appointments yet", state.user.doctor.approved ? "New bookings from patients appear here." : "The administrator has to approve you before patients can book.")
        : empty("No appointments yet", "Check your symptoms first, so that you know which doctor to see.", h("a", { class: "button primary", href: "#/" }, "Check symptoms"), h("a", { class: "button", href: "#/doctors" }, "Find a doctor")));
}

function appointmentItem(item) {
  const treats = item.role === "doctor" || (state.user.role === "admin" && item.doctor.sample);
  const change = (status, text) => action(async () => {
    await api(`appointments/${item.id}`, { status }, "PATCH");
    notify(text);
    go("#/appointments");
  });
  const { patient, doctor } = item;
  const facts = [patient.birth_year && `born ${patient.birth_year}`, patient.sex, patient.blood_group && `blood group ${patient.blood_group}`].filter(Boolean).join(", ");
  return h("li", {},
    h("div", { class: "row between" }, h("h3", {}, visitDate(item.time)), h("span", { class: `tag ${item.status}` }, STATUS[item.status])),
    item.role === "doctor"
      ? h("p", {}, `Patient: ${patient.name}`, facts && `, ${facts}`)
      : h("p", {}, `${doctor.name}, ${doctor.specialist}, ${doctor.clinic}, ${doctor.city}`),
    item.role === "doctor" && patient.allergies && h("p", {}, h("strong", {}, "Allergies: "), patient.allergies),
    item.role === "doctor" && patient.long_term && h("p", {}, h("strong", {}, "Long-term conditions: "), patient.long_term),
    item.reason && h("p", {}, `Reason: ${item.reason}`),
    item.check && h("details", {}, h("summary", {}, "Symptom check"), resultView(item.check, { forDoctor: true })),
    !treats && item.notes && h("div", {}, h("h3", {}, "Doctor's notes"), h("p", {}, item.notes)),
    treats && ["confirmed", "done"].includes(item.status) && form("Save notes", async (e) => {
      await api(`appointments/${item.id}`, { notes: e.notes.value }, "PATCH");
      notify("Notes saved. The patient can read them.");
    }, field("Notes for the patient", h("textarea", { name: "notes", maxlength: 4000, value: item.notes }))),
    h("div", { class: "row" },
      treats && item.status === "requested" && h("button", { type: "button", class: "primary", onclick: change("confirmed", "Visit confirmed.") }, "Confirm"),
      treats && item.status === "confirmed" && h("button", { type: "button", class: "primary", onclick: change("done", "Visit marked as done.") }, "Mark as done"),
      ["requested", "confirmed"].includes(item.status) && h("button", { type: "button", class: "danger", onclick: change("cancelled", "Visit cancelled.") }, "Cancel visit")));
}
