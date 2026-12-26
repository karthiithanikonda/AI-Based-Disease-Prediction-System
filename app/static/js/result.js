/* The result of a check. The history page, the appointments page and the printout show it too. */

import { URGENCY, h, mapsLink, savedDate } from "./core.js";
import { adviceLines, conditionName, doctorName, extraName, label, language, reasonText, t, tr } from "./language.js";

const LEVELS = { Likely: "likely", Possible: "possible", "Less likely": "less" };
const names = (keys) => (language() === "en" ? keys.map((key) => label(key).toLowerCase()) : keys.map(label)).join(", ");

/** The result as short sentences for reading aloud. The danger comes first. */
export function spokenResult(result) {
  const emergency = result.urgency === "emergency";
  const top = result.conditions[0];
  return [
    `${t(result.urgency)}.`,
    ...result.reasons.map((_, index) => `${reasonText(result, index)}.`),
    emergency && t("emergency_do"),
    emergency && `${t("call", { n: "112" })}.`,
    result.self_harm && t("self_harm"),
    result.clear && !emergency && t("spoken_likely", { name: conditionName(top.key, top.name) }),
    !result.clear && result.conditions.length && t("unclear"),
    !emergency && t("spoken_doctor", { name: doctorName(result.specialist, result.child) }),
    result.clear && !emergency && `${t("what_to_do")}: ${adviceLines(top).join(" ")}`,
    t("not_diagnosis"),
  ].filter(Boolean).join(" ");
}

export function resultView(result, { forDoctor = false } = {}) {
  const emergency = result.urgency === "emergency";
  return h("div", { class: "stack wide", lang: language() },
    h("div", { class: "stack tight" },
      h("h1", {}, forDoctor ? tr("Symptom check") : t("result")),
      h("p", { class: "quiet" }, savedDate(result.created), result.age !== null && `, ${t("age").toLowerCase()} ${result.age}`)),
    h("section", { class: `urgent stack ${result.urgency}` },
      h("h2", {}, t(result.urgency)),
      result.reasons.length ? h("ul", {}, result.reasons.map((_, index) => h("li", {}, reasonText(result, index)))) : null,
      emergency && h("p", {}, t("emergency_do")),
      result.self_harm && h("p", {}, t("self_harm")),
      emergency && !forDoctor && h("div", { class: "row no-print" },
        h("a", { class: "button danger primary", href: "tel:112" }, t("call", { n: "112" })),
        h("a", { class: "button danger", href: "tel:108" }, t("ambulance")),
        result.self_harm && h("a", { class: "button danger", href: "tel:14416" }, "Tele-MANAS 14416"))),
    h("div", { class: "result" },
      h("section", { class: "stack" },
        h("h2", {}, result.conditions.length ? t("could_be") : t("no_condition")),
        !result.clear && h("p", {}, result.conditions.length ? t("unclear") : t("unknown")),
        emergency && result.conditions.length > 1 && h("p", {}, t("dangerous_first")),
        h("ol", { class: "conditions" }, result.conditions.map(conditionItem)),
        h("p", { class: "quiet" }, t("numbers"))),
      h("aside", { class: "stack wide" }, !forDoctor && specialistBox(result, emergency), answersBox(result))));
}

function conditionItem(condition) {
  const percent = Math.round(condition.chance * 100);
  const bar = h("span");
  bar.style.width = `${percent}%`;
  const english = language() === "en";
  return h("li", { class: "stack tight" },
    h("div", { class: "row between" },
      h("h3", {}, conditionName(condition.key, condition.name), !english && h("span", { class: "quiet", lang: "en" }, ` ${condition.name}`)),
      h("span", { class: "num" }, `${t(LEVELS[condition.level])}, ${percent}%`)),
    h("div", { class: "bar", "aria-hidden": "true" }, bar),
    english && h("p", {}, condition.about),
    condition.because.length ? h("p", { class: "quiet small" }, t("fits", { list: names(condition.because) })) : null,
    h("details", { open: condition.level !== "Less likely" }, h("summary", {}, t("what_to_do")),
      h("div", { class: "stack tight" },
        h("ul", {}, adviceLines(condition).map((line) => h("li", {}, line))),
        h("p", {}, `${tr("Doctor")}: ${doctorName(condition.specialist)}. ${tr(URGENCY[condition.urgency])}.`))));
}

function specialistBox(result, emergency) {
  const link = `#/doctors?specialist=${encodeURIComponent(result.specialist)}${result.id ? `&check=${result.id}` : ""}`;
  return h("section", { class: "see stack" },
    h("div", { class: "stack tight" },
      h("h2", {}, t(emergency ? "after_emergency" : "doctor_to_see")),
      h("p", { class: "who" }, doctorName(result.specialist, result.child)),
      h("p", { class: "quiet", lang: "en" }, language() === "en" ? (result.child ? "Treats babies and children." : result.specialist_about) : result.child ? "Paediatrician" : result.specialist)),
    h("div", { class: "stack no-print" },
      !emergency && h("a", { class: "button primary", href: link }, t("book")),
      h("a", { class: "button", target: "_blank", rel: "noreferrer", href: mapsLink(emergency ? "emergency hospital" : result.child ? "paediatrician" : result.specialist) },
        t(emergency ? "hospitals" : "near"))));
}

function answersBox(result) {
  const rows = [["symptoms", result.symptoms.map(label)], ["not_present", result.absent.map(label)], ["now", result.extra.map(extraName)]];
  return h("section", { class: "stack" }, h("h2", {}, t("answers")),
    rows.filter(([, list]) => list.length).map(([title, list]) => h("div", {}, h("h3", {}, t(title)), h("p", {}, list.join(", ")))));
}
