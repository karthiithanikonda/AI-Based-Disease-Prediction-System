/* The symptom checker: say or choose symptoms, answer safety and follow-up questions, see the result. */

import { action, api, field, h, notify, state } from "./core.js";
import { areaName, extraName, label, language, languages, searchWords, setLanguage, t, tr } from "./language.js";
import { dayChoice, readAge, readDays } from "./numbers.js";
import { resultView, spokenResult } from "./result.js";
import { listenButton, micButton, readAnswer, say, speech } from "./speech.js";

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
  return state.result ? result(show) : symptomStep(show);
}

function symptomStep(show) {
  const { answers, facts } = state;
  const page = h("div", { class: "stack wide" });
  const draw = () => { page.lang = language(); page.replaceChildren(...build()); };
  const next = action(async () => {
    // With a danger sign nothing else matters: show the emergency advice at once.
    if (answers.symptoms.length && (await api("question", answers)).emergency) return finish(show);
    show(speech.used ? spokenSafety(show) : safetyStep(show));
  });

  const toggle = (key) => {
    const on = answers.symptoms.includes(key);
    answers.symptoms = on ? answers.symptoms.filter((item) => item !== key) : [...answers.symptoms, key];
    answers.absent = answers.absent.filter((item) => item !== key);
  };

  function build() {
    const text = h("textarea", { maxlength: 1000, placeholder: t("example") });
    const search = h("input", { type: "search", autocomplete: "off", placeholder: t("search"), "aria-label": t("search") });
    const chips = h("div", { class: "areas" });
    const title = h("h2", {});
    const understood = h("div", { class: "understood stack", role: "status", hidden: true });
    const tray = h("aside", { class: "tray stack", "aria-label": t("yours") });
    const mic = micButton({ text: t("speak"), big: true, heard: (said) => { text.value = said; }, done: (said) => { text.value = said; read(said); } });

    const chip = (symptom) => h("button", {
      type: "button", class: "chip", "data-key": symptom.key, "aria-pressed": String(answers.symptoms.includes(symptom.key)),
      onclick: () => { toggle(symptom.key); refresh(); chips.querySelector(`[data-key="${symptom.key}"]`)?.focus(); },
    }, label(symptom.key));
    const fill = () => {
      const query = search.value.trim().toLowerCase();
      const list = facts.symptoms.filter((symptom) => (query ? searchWords(symptom).includes(query) : symptom.area === area));
      title.textContent = query ? t("results") : areaName(area);
      chips.replaceChildren(...list.map(chip));
      if (!list.length) chips.append(h("p", {}, t("nothing")));
    };
    const fillTray = () => tray.replaceChildren(
      h("h2", {}, t("yours"), answers.symptoms.length ? ` (${answers.symptoms.length})` : ""),
      answers.symptoms.length
        ? h("ul", {}, answers.symptoms.map((key) => h("li", {}, label(key), h("button", {
          type: "button", class: "plain", "aria-label": `${t("remove")}: ${label(key)}`, onclick: () => { toggle(key); refresh(); },
        }, t("remove")))))
        : h("p", { class: "quiet" }, t("choose_one")),
      h("button", { type: "button", class: "primary", onclick: next }, answers.symptoms.length ? t("continue") : t("cannot_find")));
    const refresh = () => { understood.hidden = true; fill(); fillTray(); };

    /** Find the symptoms in a text and ask the person to confirm them. A wrong word can change the result. */
    const read = async (said) => {
      try {
        const found = await api("read", { text: said.slice(0, 1000) });
        answers.symptoms = [...new Set([...answers.symptoms, ...found.present])];
        answers.absent = [...new Set([...answers.absent, ...found.absent])].filter((key) => !answers.symptoms.includes(key));
        answers.days = readDays(said) ?? answers.days;
        refresh();
        const none = !answers.symptoms.length;
        const absent = answers.absent.length ? `${t("absent_said", { list: answers.absent.map(label).join(", ") })} ` : "";
        const message = !found.present.length && !found.absent.length || none ? absent + t("not_found")
          : absent + t("understood", { list: answers.symptoms.map(label).join(", ") });
        understood.replaceChildren(h("p", {}, message), h("div", { class: "row" },
          !none && h("button", { type: "button", class: "primary", onclick: next }, t("right")),
          speech.used && h("button", { type: "button", onclick: () => { answers.symptoms = []; answers.absent = []; text.value = ""; refresh(); mic.click(); } }, t("again_speak"))));
        understood.hidden = false;
        understood.scrollIntoView({ block: "center" });
        if (speech.used) say(message);
      } catch (error) { notify(error.message); }
    };

    const choose = (name) => { area = name; draw(); page.querySelector(`[data-pick="${name}"]`)?.focus(); };
    search.addEventListener("input", fill);
    fill();
    fillTray();

    return [
      h("div", { class: "row", role: "group", "aria-label": "Language" }, languages().map(([code, name]) => h("button", {
        type: "button", class: "chip", lang: code, "aria-pressed": String(code === language()),
        onclick: () => { setLanguage(code); draw(); page.querySelector(`button[lang="${code}"]`)?.focus(); },
      }, name))),
      h("div", { class: "stack tight" }, h("h1", {}, t("title")), h("p", { class: "quiet" }, t("intro"))),
      h("section", { class: "speak" }, mic,
        h("div", { class: "stack tight" }, h("p", {}, t("speak_hint")), h("p", { class: "quiet small" }, t("privacy")))),
      understood,
      h("div", { class: "checker" },
        h("div", { class: "figure" }, figure(choose),
          h("div", { class: "areas", role: "group", "aria-label": "Body parts" }, Object.keys(facts.areas).map((name) =>
            h("button", { type: "button", class: "chip", "data-pick": name, "aria-pressed": String(name === area), onclick: () => choose(name) }, areaName(name))))),
        h("div", { class: "stack wide" },
          h("form", {
            class: "stack",
            onsubmit: (event) => {
              event.preventDefault();
              if (text.value.trim()) read(text.value);
              else text.focus();
            },
          }, field(t("write"), text), h("div", {}, h("button", {}, t("find")))),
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
  const days = h("select", { value: answers.days ? dayChoice(answers.days) : "" }, ["", 1, 4, 8, 14, 60].map((value) => h("option", { value }, t(value ? `d${value}` : "choose"))));
  const ticks = Object.keys(facts.extra).map((key) =>
    h("label", { class: "tick" }, h("input", {
      type: "checkbox", value: key, checked: answers.extra.includes(key),
    }), extraName(key)));
  return h("div", { class: "stack wide question", lang: language() },
    h("div", { class: "stack tight" }, h("h1", {}, t("safety")), h("p", { class: "quiet" }, t("safety_why"))),
    listenButton([t("happening"), ...Object.keys(facts.extra).map((key) => `${extraName(key)}.`)].join(" ")),
    h("form", {
      class: "stack wide",
      onsubmit: async (event) => {
        event.preventDefault();
        answers.age = age.value === "" ? null : Number(age.value);
        answers.days = days.value === "" ? null : Number(days.value);
        answers.extra = ticks.map((tick) => tick.firstChild).filter((box) => box.checked).map((box) => box.value);
        if (!answers.symptoms.length && !answers.extra.length) return notify(t("go_back"));
        try { await nextStep(show, 0); } catch (error) { notify(error.message); }
      },
    },
    h("fieldset", { class: "stack" }, h("legend", {}, t("happening")), h("div", {}, ticks)),
    h("div", { class: "grid2" }, field(t("age"), age), field(t("how_long"), days)),
    h("div", { class: "row" }, h("button", { class: "primary" }, t("continue")),
      h("button", { type: "button", class: "plain", onclick: () => show(symptomStep(show)) }, t("back")))));
}

async function finish(show) {
  state.result = await api("check", state.answers);
  show(result(show));
}

/** One question on the page, with large buttons and a microphone. `hear` gets the spoken words and returns false if they do not fit. */
function questionView({ title, note, read = title, body, buttons, hear, end }) {
  const mic = micButton({ text: t("answer_voice"), done: (said) => {
    Promise.resolve(hear(said)).then((understood) => {
      if (understood !== false) return;
      notify(`${said}? ${t("not_understood")}`);
      say(t("not_understood"));
    }).catch((error) => notify(error.message));
  } });
  return h("div", { class: "stack wide question", lang: language() },
    h("div", { class: "stack" }, note && h("p", { class: "quiet" }, note), h("h1", { class: "asked" }, title)),
    body,
    buttons && h("div", { class: "answers" }, buttons.map(([sign, text, work]) =>
      h("button", { type: "button", onclick: action(work) }, sign && h("span", { "aria-hidden": "true", class: "sign" }, sign), text))),
    h("div", { class: "row" }, mic, listenButton(read)),
    end);
}

/** Buttons and voice for a yes, a no and "not sure". */
function yesNo(yes, no, unsure = no) {
  const work = { symptoms: yes, absent: no, skipped: unsure };
  return {
    buttons: [["✓", t("yes"), yes], ["✕", t("no"), no], ["?", t("unsure"), unsure]],
    hear: (said) => work[readAnswer(said)]?.() ?? (readAnswer(said) ? undefined : false),
  };
}

/** The safety questions one by one, for people who use the voice. */
function spokenSafety(show) {
  const { answers, facts } = state;
  const signs = Object.keys(facts.extra);
  const askSign = (index) => show(index === signs.length ? askAge() : questionView({
    title: `${extraName(signs[index])}?`,
    ...yesNo(() => { answers.extra = [signs[index]]; return finish(show); }, () => askSign(index + 1)),
  }));
  const askAge = () => {
    const age = h("input", { type: "number", min: 0, max: 120, inputmode: "numeric", "aria-label": t("age") });
    const next = () => {
      answers.age = age.value === "" ? null : Number(age.value);
      show(askDays());
    };
    return questionView({
      title: t("age_question"),
      body: h("form", { class: "row", onsubmit: (event) => { event.preventDefault(); next(); } }, age, h("button", { class: "primary" }, t("continue"))),
      hear: (said) => {
        const years = readAge(said);
        if (years === null) return false;
        age.value = years;
        say(t("heard_age", { n: years }));
        return true;
      },
    });
  };
  const askDays = () => {
    const take = (days) => { answers.days = days; return nextStep(show, 0); };
    return questionView({
      title: t("how_long"),
      buttons: [1, 4, 8, 14, 60].map((days) => ["", t(`d${days}`), () => take(days)]),
      hear: (said) => {
        const days = readDays(said);
        return days === null ? false : take(days);
      },
    });
  };
  const list = signs.map((sign) => extraName(sign));
  return questionView({
    title: t("any_now"), read: [t("any_now"), ...list.map((name) => `${name}.`)].join(" "),
    body: h("ul", { class: "big" }, list.map((name) => h("li", {}, name))),
    ...yesNo(() => askSign(0), () => show(askAge()), () => askSign(0)),
  });
}

async function nextStep(show, number) {
  const { answers } = state;
  // Someone in danger should see the advice at once, not more questions.
  const next = answers.extra.length || number >= QUESTIONS ? { key: null } : await api("question", answers);
  if (!next.key) return finish(show);
  const answer = async (list) => {
    answers[list] = [...answers[list], next.key];
    await nextStep(show, number + 1);
  };
  const name = language() === "en" ? label(next.key).toLowerCase() : label(next.key);
  show(questionView({
    title: t("also", { name }), note: t("question", { n: number + 1, of: QUESTIONS }),
    ...yesNo(() => answer("symptoms"), () => answer("absent"), () => answer("skipped")),
    end: h("div", {}, h("button", { type: "button", class: "plain", onclick: action(() => nextStep(show, QUESTIONS)) }, t("skip"))),
  }));
}

function result(show) {
  const again = () => { state.answers = fresh(); state.result = null; area = "general"; speech.used = false; show(symptomStep(show)); };
  return h("div", { class: "stack wide", lang: language() }, listenButton(spokenResult(state.result)), resultView(state.result),
    h("div", { class: "row no-print" },
      h("button", { type: "button", onclick: again }, t("new_check")),
      h("button", { type: "button", onclick: () => window.print() }, t("print")),
      !state.result.id && h("p", { class: "quiet" }, h("a", { href: "#/signin" }, tr("Sign in")), " ", tr("to save your next check in your history."))));
}
