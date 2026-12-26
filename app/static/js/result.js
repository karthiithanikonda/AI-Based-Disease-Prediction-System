/* The result of a check. The history page, the appointments page and the printout show it too. */

import { URGENCY, h, label, mapsLink, savedDate, state } from "./core.js";

const HEADINGS = {
  emergency: "Get medical help now",
  soon: "See a doctor in the next day or two",
  routine: "Book a normal visit if it does not get better",
};

export function resultView(result, { forDoctor = false } = {}) {
  const emergency = result.urgency === "emergency";
  return h("div", { class: "stack wide" },
    h("div", { class: "stack tight" },
      h("h1", {}, forDoctor ? "Symptom check" : "Your result"),
      h("p", { class: "quiet" }, savedDate(result.created), result.age !== null && `, age ${result.age}`)),
    h("section", { class: `urgent stack ${result.urgency}` },
      h("h2", {}, HEADINGS[result.urgency]),
      result.reasons.length ? h("ul", {}, result.reasons.map((reason) => h("li", {}, reason))) : null,
      emergency && h("p", {}, "Call an ambulance or go to the nearest hospital. Do not wait for an appointment, and do not drive yourself."),
      result.self_harm && h("p", {}, "You do not have to go through this alone. Tele-MANAS is free in India, day and night. Stay with someone you trust until you get help."),
      emergency && !forDoctor && h("div", { class: "row no-print" },
        h("a", { class: "button danger primary", href: "tel:112" }, "Call 112"),
        h("a", { class: "button danger", href: "tel:108" }, "Ambulance 108"),
        result.self_harm && h("a", { class: "button danger", href: "tel:14416" }, "Tele-MANAS 14416"))),
    h("div", { class: "result" },
      h("section", { class: "stack" },
        h("h2", {}, result.conditions.length ? "What it could be" : "No condition to show"),
        !result.clear && h("p", {}, result.conditions.length
          ? "Your answers fit several conditions, so none of these is clear. A doctor can find the real cause."
          : "The answers do not name a symptom the model knows."),
        emergency && result.conditions.length > 1 && h("p", {}, "The most dangerous ones are listed first."),
        h("ol", { class: "conditions" }, result.conditions.map(conditionItem)),
        h("p", { class: "quiet" }, "The numbers compare the conditions this app knows. They are not the chance that you have the disease, and this is not a diagnosis.")),
      h("aside", { class: "stack wide" }, !forDoctor && specialistBox(result, emergency), answersBox(result))));
}

function conditionItem(condition) {
  const percent = Math.round(condition.chance * 100);
  const bar = h("span");
  bar.style.width = `${percent}%`;
  return h("li", { class: "stack tight" },
    h("div", { class: "row between" }, h("h3", {}, condition.name), h("span", { class: "num" }, `${condition.level}, ${percent}%`)),
    h("div", { class: "bar", "aria-hidden": "true" }, bar),
    h("p", {}, condition.about),
    condition.because.length ? h("p", { class: "quiet small" }, `Fits your answers: ${condition.because.join(", ").toLowerCase()}.`) : null,
    h("details", { open: condition.level !== "Less likely" }, h("summary", {}, "What to do"),
      h("ul", {}, condition.advice.map((line) => h("li", {}, line))),
      h("p", {}, `Doctor: ${condition.specialist}. ${URGENCY[condition.urgency]}.`)));
}

function specialistBox(result, emergency) {
  const name = result.child ? "Child doctor (paediatrician)" : result.specialist;
  const link = `#/doctors?specialist=${encodeURIComponent(result.specialist)}${result.id ? `&check=${result.id}` : ""}`;
  return h("section", { class: "see stack" },
    h("div", { class: "stack tight" },
      h("h2", {}, emergency ? "After the emergency, see a" : "Doctor to see"),
      h("p", { class: "who" }, name),
      h("p", { class: "quiet" }, result.child ? "Treats babies and children." : result.specialist_about)),
    h("div", { class: "stack no-print" },
      !emergency && h("a", { class: "button primary", href: link }, "Book an appointment"),
      h("a", { class: "button", target: "_blank", rel: "noreferrer", href: mapsLink(emergency ? "emergency hospital" : result.child ? "paediatrician" : result.specialist) },
        emergency ? "Hospitals near me on the map" : "Find one near me on the map")));
}

function answersBox(result) {
  const rows = [["Symptoms", result.symptoms.map(label)], ["Not present", result.absent.map(label)], ["Happening now", result.extra.map((key) => state.facts.extra[key])]];
  return h("section", { class: "stack" }, h("h2", {}, "Answers"),
    rows.filter(([, list]) => list.length).map(([title, list]) => h("div", {}, h("h3", {}, title), h("p", {}, list.join(", ")))));
}
