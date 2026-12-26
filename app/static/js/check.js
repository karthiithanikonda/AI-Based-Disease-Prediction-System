/* The symptom checker: choose symptoms, answer safety questions, answer follow-up questions, see the result. */

import { action, api, field, h, label, notify, state } from "./core.js";
import { resultView } from "./result.js";

const QUESTIONS = 4;
const fresh = () => ({ symptoms: [], absent: [], skipped: [], extra: [], age: null, days: null });
let area = "general";

const SHAPES = [
  ["joints", "M58 118 Q44 120 40 140 L28 212 Q26 224 34 226 Q42 227 45 216 L62 152 Z"],
  ["joints", "M142 118 Q156 120 160 140 L172 212 Q174 224 166 226 Q158 227 155 216 L138 152 Z"],
  ["joints", "M68 246 L98 246 L95 366 Q94 376 84 376 Q74 376 73 366 Z"],
  ["joints", "M132 246 L102 246 L105 366 Q106 376 116 376 Q126 376 127 366 Z"],
  ["chest", "M66 112 L134 112 Q142 114 141 126 L136 164 L64 164 L59 126 Q58 114 66 112 Z"],
  ["stomach", "M64 167 L136 167 L134 212 L66 212 Z"],
  ["urine", "M66 215 L134 215 L133 243 L67 243 Z"],
  ["head", "M66 48 Q66 14 100 14 Q134 14 134 48 Z"],
  ["eyes", "M66 51 L134 51 L133 66 L67 66 Z"],
  ["ent", "M68 69 L132 69 Q128 92 112 97 L112 109 L88 109 L88 97 Q72 92 68 69 Z"],
];

function figure(choose) {
  const space = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(space, "svg");
  svg.setAttribute("viewBox", "20 8 160 376");
  // The buttons under the figure do the same and work with a keyboard and a screen reader.
  svg.setAttribute("aria-hidden", "true");
  for (const [name, path] of SHAPES) {
    const shape = document.createElementNS(space, "path");
    shape.setAttribute("d", path);
    shape.dataset.area = name;
    // "Whole body" and "Skin" have no single place on the figure.
    shape.classList.toggle("on", name === area || area === "general" || area === "skin");
    shape.addEventListener("click", () => choose(name));
    svg.append(shape);
  }
  return svg;
}

export function checkPage(show) {
  state.answers ??= fresh();
  if (state.result) return result(show);
  return symptomStep(show);
}

function symptomStep(show) {
  const { answers, facts } = state;
  const page = h("div", { class: "stack wide" });
  const draw = () => page.replaceChildren(...build());

  const toggle = (key) => {
    const on = answers.symptoms.includes(key);
    answers.symptoms = on ? answers.symptoms.filter((item) => item !== key) : [...answers.symptoms, key];
    answers.absent = answers.absent.filter((item) => item !== key);
  };
  const refocus = (selector) => page.querySelector(selector)?.focus();

  function build() {
    const text = h("textarea", { maxlength: 1000, placeholder: "For example: I have fever and headache for 3 days, no cough" });
    const search = h("input", { type: "search", autocomplete: "off", placeholder: "Search all symptoms", "aria-label": "Search all symptoms" });
    const chips = h("div", { class: "areas" });
    const chip = (symptom) => h("button", {
      type: "button", class: "chip", "data-key": symptom.key, "aria-pressed": String(answers.symptoms.includes(symptom.key)),
      onclick: () => { toggle(symptom.key); fill(); tray.replaceChildren(...trayContent()); chips.querySelector(`[data-key="${symptom.key}"]`)?.focus(); },
    }, symptom.label);
    const title = h("h2", {});
    const found = h("p", { role: "status" });
    const fill = () => {
      const query = search.value.trim().toLowerCase();
      const list = facts.symptoms.filter((symptom) => query
        ? [symptom.label.toLowerCase(), ...symptom.words].some((word) => word.includes(query))
        : symptom.area === area);
      title.textContent = query ? "Search results" : facts.areas[area];
      chips.replaceChildren(...list.map(chip));
      if (!list.length) chips.append(h("p", {}, "Nothing found. Try another word, or choose a body part."));
    };
    search.addEventListener("input", fill);

    const choose = (name) => { area = name; draw(); refocus(`[data-pick="${name}"]`); };
    const trayContent = () => [
      h("h2", {}, answers.symptoms.length ? `Your symptoms (${answers.symptoms.length})` : "Your symptoms"),
      answers.symptoms.length
        ? h("ul", {}, answers.symptoms.map((key) => h("li", {}, label(key), h("button", {
          type: "button", class: "plain", "aria-label": `Remove ${label(key)}`,
          onclick: () => { toggle(key); fill(); tray.replaceChildren(...trayContent()); },
        }, "Remove"))))
        : h("p", { class: "quiet" }, "Choose at least one. Two or more give a better answer."),
      h("button", { type: "button", class: "primary", onclick: () => show(safetyStep(show)) },
        answers.symptoms.length ? "Continue" : "I cannot find mine"),
    ];
    const tray = h("aside", { class: "tray stack", "aria-label": "Your symptoms" }, trayContent());
    fill();

    return [
      h("div", { class: "stack tight" },
        h("h1", {}, "What is bothering you?"),
        h("p", { class: "quiet" }, "Get the likely causes, how urgent it is, and which kind of doctor to see.")),
      h("div", { class: "checker" },
        h("div", { class: "figure" }, figure(choose),
          h("div", { class: "areas", role: "group", "aria-label": "Body parts" }, Object.entries(facts.areas).map(([name, text]) =>
            h("button", { type: "button", class: "chip", "data-pick": name, "aria-pressed": String(name === area), onclick: () => choose(name) }, text)))),
        h("div", { class: "stack wide" },
          h("form", {
            class: "stack",
            onsubmit: async (event) => {
              event.preventDefault();
              if (!text.value.trim()) return text.focus();
              try {
                const read = await api("read", { text: text.value });
                answers.symptoms = [...new Set([...answers.symptoms, ...read.present])];
                answers.absent = [...new Set([...answers.absent, ...read.absent])].filter((key) => !answers.symptoms.includes(key));
                found.textContent = (read.present.length
                  ? `Found: ${read.present.map(label).join(", ")}. Check the list before you continue.`
                  : "No symptom was found in this text. Please choose from the lists.");
                fill();
                tray.replaceChildren(...trayContent());
              } catch (error) { notify(error.message); }
            },
          }, field("Write it in your own words", text), h("div", {}, h("button", {}, "Find symptoms")), found),
          h("div", { class: "stack" }, title, search, chips)),
        tray),
    ];
  }
  draw();
  return page;
}

function safetyStep(show) {
  const { answers, facts, user } = state;
  const age = h("input", { type: "number", min: 0, max: 120, inputmode: "numeric", value: answers.age ?? (user?.birth_year ? new Date().getFullYear() - user.birth_year : "") });
  const days = h("select", { value: answers.days ?? "" }, [["", "Choose"], [1, "Today or yesterday"], [4, "A few days"], [8, "About a week"], [14, "Two weeks or more"], [60, "Months"]]
    .map(([value, text]) => h("option", { value }, text)));
  const ticks = Object.entries(facts.extra).map(([key, text]) =>
    h("label", { class: "tick" }, h("input", { type: "checkbox", value: key, checked: answers.extra.includes(key) }), text));
  return h("div", { class: "stack wide question" },
    h("div", { class: "stack tight" }, h("h1", {}, "Two quick safety questions"), h("p", { class: "quiet" }, "They help to decide how urgent this is.")),
    h("form", {
      class: "stack wide",
      onsubmit: async (event) => {
        event.preventDefault();
        answers.age = age.value === "" ? null : Number(age.value);
        answers.days = days.value === "" ? null : Number(days.value);
        answers.extra = ticks.map((tick) => tick.firstChild).filter((box) => box.checked).map((box) => box.value);
        if (!answers.symptoms.length && !answers.extra.length) return notify("Go back and choose at least one symptom.");
        try { await nextStep(show, 0); } catch (error) { notify(error.message); }
      },
    },
    h("fieldset", { class: "stack" }, h("legend", {}, "Is any of this happening now?"), h("div", {}, ticks)),
    h("div", { class: "grid2" }, field("Age", age), field("How long has it lasted?", days)),
    h("div", { class: "row" }, h("button", { class: "primary" }, "Continue"),
      h("button", { type: "button", class: "plain", onclick: () => show(symptomStep(show)) }, "Back"))));
}

async function nextStep(show, number) {
  const { answers } = state;
  // Someone in danger should see the advice at once, not more questions.
  const next = answers.extra.length || number >= QUESTIONS ? { key: null } : await api("question", answers);
  if (!next.key) {
    state.result = await api("check", answers);
    return show(result(show));
  }
  const reply = (list) => action(async () => {
    answers[list] = [...answers[list], next.key];
    await nextStep(show, number + 1);
  });
  show(h("div", { class: "stack wide question" },
    h("div", { class: "stack" }, h("p", { class: "quiet" }, `Question ${number + 1} of up to ${QUESTIONS}`), h("h1", { class: "asked" }, "Do you also have this: ", next.label.toLowerCase(), "?")),
    h("div", { class: "answers" },
      h("button", { type: "button", onclick: reply("symptoms") }, "Yes"),
      h("button", { type: "button", onclick: reply("absent") }, "No"),
      h("button", { type: "button", onclick: reply("skipped") }, "Not sure")),
    h("div", {}, h("button", { type: "button", class: "plain", onclick: action(() => nextStep(show, QUESTIONS)) }, "Skip to the result"))));
}

function result(show) {
  const again = () => { state.answers = fresh(); state.result = null; area = "general"; show(symptomStep(show)); };
  return h("div", { class: "stack wide" }, resultView(state.result),
    h("div", { class: "row no-print" },
      h("button", { type: "button", onclick: again }, "Start a new check"),
      h("button", { type: "button", onclick: () => window.print() }, "Print or save as PDF"),
      !state.result.id && h("p", { class: "quiet" }, h("a", { href: "#/signin" }, "Sign in"), " before a check to save it in your history.")));
}
