/* The microphone and the reading voice. Both are part of the browser. */

import { h, notify } from "./core.js";
import { language, t } from "./language.js";

const Recognition = window.SpeechRecognition ?? window.webkitSpeechRecognition;
const TAGS = { en: "en-IN", te: "te-IN", hi: "hi-IN" };
const SILENCE = 2500; // Stop this long after the last word.
const YES = /\b(yes|yeah|yep|haan|ha|avunu|undi)\b|అవును|ఉంది|ఉన్నాయి|हां|हाँ|जी|^\s*है/i;
const NO = /\b(no|nope|nahi|nahin|ledu|kadu)\b|లేదు|లేవు|కాదు|नहीं|नही/i;
const UNSURE = /not sure|don'?t know|తెలియదు|తెలీదు|पता नहीं|मालूम नहीं/i;

/** Set after the person used the microphone, so that the next steps are read aloud without asking. */
export const speech = { used: false };
let current = null;

/** Yes, no or not sure in the three languages, or null. "Not sure" and "no" are tested first, because they can contain a yes. */
export function readAnswer(text) {
  if (UNSURE.test(text)) return "skipped";
  if (NO.test(text)) return "absent";
  return YES.test(text) ? "symptoms" : null;
}

export function stopSpeech() {
  window.speechSynthesis?.cancel();
  current?.abort();
}

/** A microphone button. `done` gets the text when the person stops speaking. `heard` shows the words while they speak. */
export function micButton({ text, big = false, heard = () => {}, done }) {
  const name = h("span", {}, text);
  const button = h("button", { type: "button", class: big ? "mic big" : "mic", "aria-pressed": "false", onclick: toggle }, micIcon(), name);

  function toggle() {
    if (!Recognition) return notify(t("no_mic"));
    if (button.getAttribute("aria-pressed") === "true") return current?.stop();
    stopSpeech();
    notify("");
    const recognition = new Recognition();
    let words = "";
    let problem = "";
    let timer;
    current = recognition;
    recognition.lang = TAGS[language()];
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.onresult = (event) => {
      words = [...event.results].map((result) => result[0].transcript.trim()).join(" ");
      heard(words);
      clearTimeout(timer);
      timer = setTimeout(() => recognition.stop(), SILENCE);
    };
    recognition.onerror = (event) => { problem = event.error; };
    recognition.onend = () => {
      clearTimeout(timer);
      if (current === recognition) current = null;
      button.setAttribute("aria-pressed", "false");
      name.textContent = text;
      if (problem === "aborted" || !button.isConnected) return;
      if (words.trim()) {
        speech.used = true;
        return done(words.trim());
      }
      notify(t(["not-allowed", "service-not-allowed", "audio-capture"].includes(problem) ? "mic_blocked" : problem === "network" ? "mic_offline" : "heard_nothing"));
    };
    try {
      recognition.start();
    } catch {
      return notify(t("heard_nothing"));
    }
    button.setAttribute("aria-pressed", "true");
    name.textContent = t("listening");
  }
  return button;
}

function micIcon() {
  const space = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(space, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS(space, "path");
  path.setAttribute("d", "M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3ZM5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3.5M8.5 21.5h7");
  svg.append(path);
  return svg;
}

function voices() {
  const list = window.speechSynthesis.getVoices();
  if (list.length) return Promise.resolve(list);
  // Browsers load the voices late.
  return new Promise((resolve) => {
    const finish = () => resolve(window.speechSynthesis.getVoices());
    window.speechSynthesis.addEventListener("voiceschanged", finish, { once: true });
    setTimeout(finish, 1500);
  });
}

/** Read text aloud in the chosen language, sentence by sentence because browsers cut long texts off. */
export async function say(text) {
  if (!window.speechSynthesis) return notify(t("no_voice"));
  window.speechSynthesis.cancel();
  const code = language();
  const fitting = (await voices()).filter((voice) => voice.lang.toLowerCase().startsWith(code));
  if (!fitting.length && code !== "en") return notify(t("no_voice"));
  const voice = fitting.find((item) => item.lang.replace("_", "-") === TAGS[code]) ?? fitting[0];
  for (const sentence of text.split(/(?<=[.?!।])\s+/)) {
    const part = new SpeechSynthesisUtterance(sentence);
    part.lang = TAGS[code];
    if (voice) part.voice = voice;
    part.rate = 0.9;
    window.speechSynthesis.speak(part);
  }
}

/** A "Read aloud" button. The text is read at once when the person is using the voice. */
export function listenButton(text) {
  if (speech.used) setTimeout(() => say(text), 300);
  return h("div", { class: "row no-print" },
    h("button", { type: "button", onclick: () => say(text) }, t("listen")),
    h("button", { type: "button", class: "plain", onclick: () => window.speechSynthesis?.cancel() }, t("stop")));
}
