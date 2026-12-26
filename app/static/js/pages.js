/* History, the list of conditions, how the model works, and administration. */

import { URGENCY, action, api, empty, field, h, notify, options, savedDate, state } from "./core.js";
import { adviceLines, conditionName, doctorName, label, language, specialistOptions, tr } from "./language.js";
import { go } from "./main.js";
import { resultView } from "./result.js";

export async function historyPage(params) {
  if (params.get("id")) {
    const found = await api(`checks/${Number(params.get("id"))}`);
    return h("div", { class: "stack wide" }, h("p", { class: "no-print" }, h("a", { href: "#/history" }, tr("Back to my history"))), resultView(found),
      h("div", { class: "no-print" }, h("button", { type: "button", onclick: () => window.print() }, "Print or save as PDF")));
  }
  const list = await api("checks");
  return h("div", { class: "stack wide" }, h("h1", {}, tr("My history")),
    list.length ? h("ul", { class: "list" }, list.map((item) => h("li", {},
      h("div", { class: "row between" }, h("h2", {}, item.conditions[0] ? conditionName(item.conditions[0].key, item.conditions[0].name) : tr("Safety check")), h("span", { class: `tag ${item.urgency}` }, tr(URGENCY[item.urgency]))),
      h("p", {}, item.symptoms.map(label).join(", ")),
      h("p", { class: "quiet" }, `${savedDate(item.created)}. ${tr("Doctor to see:")} ${doctorName(item.specialist, item.child)}.`),
      h("div", { class: "row" }, h("a", { class: "button", href: `#/history?id=${item.id}` }, tr("Open result")),
        h("button", { type: "button", class: "plain", onclick: action(async () => { await api(`checks/${item.id}`, undefined, "DELETE"); notify(tr("Check deleted.")); go("#/history"); }) }, tr("Delete"))))))
      : empty(tr("No checks yet"), tr("Every check you do while signed in is saved here."), h("a", { class: "button primary", href: "#/" }, tr("Check symptoms"))));
}

export function conditionsPage() {
  const search = h("input", { type: "search", autocomplete: "off" });
  const kind = h("select", {}, options(specialistOptions(), tr("All doctors")));
  const count = h("p", { class: "quiet", role: "status" });
  const list = h("div", { class: "columns" });
  const draw = () => {
    const query = search.value.trim().toLowerCase();
    const found = state.facts.conditions.filter((c) => (!kind.value || c.specialist === kind.value) && `${c.name} ${c.about} ${conditionName(c.key, "")}`.toLowerCase().includes(query));
    count.textContent = `${tr("Conditions")}: ${found.length}`;
    list.replaceChildren(...found.map((c) => h("details", {}, h("summary", {}, conditionName(c.key, c.name), language() !== "en" && ` (${c.name})`),
      h("div", { class: "stack tight" }, language() === "en" && h("p", {}, c.about), h("ul", {}, adviceLines(c).map((line) => h("li", {}, line))),
        h("p", {}, h("strong", {}, doctorName(c.specialist)), `. ${tr(URGENCY[c.urgency])}.`)))));
  };
  search.addEventListener("input", draw);
  kind.addEventListener("change", draw);
  draw();
  return h("div", { class: "stack wide" }, h("h1", {}, tr("Conditions and their doctors")),
    h("div", { class: "grid2" }, field(tr("Search"), search), field(tr("Doctor"), kind)), count, list);
}

const percent = (value) => `${(value * 100).toFixed(1)}%`;

export function aboutPage() {
  const { metrics } = state.facts;
  const app = metrics.models["Naive Bayes (used in the app)"];
  return h("div", { class: "stack wide" }, h("h1", {}, "How it works"),
    h("p", {}, `The model compares your answers with ${metrics.rows.toLocaleString("en-IN")} training examples of ${metrics.conditions} conditions. Safety rules check for danger signs separately, so an emergency warning does not depend on the model.`),
    h("dl", { class: "facts" }, [
      [percent(app.all.top3), "right condition in the first three, all symptoms given"],
      [percent(app.three.top3), "right condition in the first three, only three symptoms given"],
      [percent(app.three.first), "right condition first, only three symptoms given"],
    ].map(([value, text]) => h("div", {}, h("dt", {}, text), h("dd", {}, value)))),
    h("section", { class: "stack" }, h("h2", {}, "Models compared"),
      h("p", {}, "Each example was scored by a model that had not seen it."),
      h("div", { class: "scroll" }, h("table", {},
        h("thead", {}, h("tr", {}, h("th", {}, "Model"), ["All symptoms: first", "All: in first three", "Three symptoms: first", "Three: in first three"].map((text) => h("th", { class: "num" }, text)))),
        h("tbody", {}, Object.entries(metrics.models).map(([name, m]) => h("tr", {}, h("td", {}, name),
          [m.all.first, m.all.top3, m.three.first, m.three.top3].map((value) => h("td", { class: "num" }, percent(value)))))))),
      h("p", {}, "Naive Bayes is used because it scores close to the best model, can explain each answer, and can use a \"no\" as well as a \"yes\".")),
    h("section", { class: "stack" }, h("h2", {}, "Limits"), h("ul", {},
      h("li", {}, "The training examples were computer-generated from disease and symptom statistics. They are not patient records, so results with real people will be lower."),
      h("li", {}, "It has not been tested in a clinic and must not be used to decide on treatment."),
      h("li", {}, "It knows only the conditions in its list. Cancer and rare diseases are not included."),
      h("li", {}, "The advice texts were written for this student project and have not been reviewed by a doctor."),
      h("li", {}, "The Telugu and Hindi words have not been checked by a doctor or a professional translator."))),
    h("section", { class: "stack" }, h("h2", {}, "Your data"), h("p", {}, "Everything is saved in one database file on this computer. Your answers are not sent anywhere, with two exceptions that you start yourself: the microphone uses the speech service of your browser (Google in Chrome, Microsoft in Edge) to turn your voice into text, and a map link opens Google Maps.")));
}

export async function adminPage() {
  const data = await api("admin");
  const samples = action(async () => {
    await api("admin/samples", data.samples ? undefined : {}, data.samples ? "DELETE" : "POST");
    notify(data.samples ? "Sample doctors removed." : "Sample doctors added.");
    go("#/admin");
  });
  return h("div", { class: "stack wide" }, h("h1", {}, "Administration"),
    h("dl", { class: "facts" }, ["patients", "doctors", "checks", "appointments"].map((name) => h("div", {}, h("dt", {}, name), h("dd", {}, data[name])))),
    h("section", { class: "stack" },
      h("div", { class: "row between" }, h("h2", {}, "Doctors"), h("button", { type: "button", onclick: samples }, data.samples ? "Remove sample doctors" : "Add sample doctors")),
      h("p", { class: "quiet" }, "Check the registration number before you approve a doctor. Sample doctors are for trying out the app. You answer their appointments. Removing them also removes those appointments."),
      data.list.length ? h("ul", { class: "list" }, data.list.map((doctor) => h("li", {},
        h("div", { class: "row between" },
          h("div", { class: "stack tight" }, h("h3", {}, doctor.name), h("p", {}, `${doctor.specialist}, ${doctor.clinic}, ${doctor.city}`),
            !doctor.sample && h("p", { class: "quiet" }, `${doctor.email}. Registration: ${doctor.registration || "not given"}`)),
          h("button", {
            type: "button", class: doctor.approved ? "" : "primary",
            onclick: action(async () => { await api(`admin/doctors/${doctor.id}`, { approved: !doctor.approved }, "PATCH"); notify(doctor.approved ? "Doctor hidden from patients." : "Doctor approved."); go("#/admin"); }),
          }, doctor.approved ? "Stop showing" : "Approve")))))
        : empty("No doctors yet", "Doctors can register on the sign-up page. Add sample doctors to try booking now.")));
}
