/* The words of the symptom checker in English, Telugu and Hindi. Telugu and Hindi come from app/languages. */

import { state } from "./core.js";

const ENGLISH = {
  title: "What is bothering you?",
  intro: "Get the likely causes, how urgent it is, and which kind of doctor to see.",
  speak: "Speak",
  listening: "Listening. Press to stop",
  speak_hint: "Press and say your symptoms. For example: I have fever and headache, no cough.",
  privacy: "Your browser's company (Google or Microsoft) turns your voice into text.",
  write: "Or write it here",
  example: "For example: I have had fever and headache for 3 days, no cough",
  find: "Find symptoms",
  understood: "I understood: {list}. Is this right?",
  absent_said: "Not present: {list}.",
  not_found: "No symptom was found. Say it again, or choose from the lists below.",
  right: "Yes, this is right",
  again_speak: "Say it again",
  yours: "Your symptoms",
  choose_one: "Choose at least one. Two or more give a better answer.",
  remove: "Remove",
  continue: "Continue",
  cannot_find: "I cannot find mine",
  search: "Search all symptoms",
  results: "Search results",
  nothing: "Nothing found. Try another word, or choose a body part.",
  safety: "Two quick safety questions",
  safety_why: "They help to decide how urgent this is.",
  happening: "Is any of this happening now? If so, tick it.",
  age: "Age",
  how_long: "How long has it lasted?",
  choose: "Choose",
  d1: "Today or yesterday",
  d4: "A few days",
  d8: "About a week",
  d14: "Two weeks or more",
  d60: "Months",
  back: "Back",
  go_back: "Go back and choose at least one symptom.",
  question: "Question {n} of up to {of}",
  also: "Do you also have this: {name}?",
  yes: "Yes",
  no: "No",
  unsure: "Not sure",
  skip: "Skip to the result",
  answer_voice: "Say the answer",
  listen: "Read aloud",
  stop: "Stop",
  result: "Your result",
  emergency: "Get medical help now",
  soon: "See a doctor in the next day or two",
  routine: "Book a normal visit if it does not get better",
  emergency_do: "Call an ambulance or go to the nearest hospital. Do not wait for an appointment, and do not drive yourself.",
  self_harm: "You do not have to go through this alone. Tele-MANAS on 14416 is free in India, day and night. Stay with someone you trust.",
  call: "Call {n}",
  ambulance: "Ambulance 108",
  could_be: "What it could be",
  no_condition: "No condition to show",
  unclear: "Your answers fit several conditions, so none of these is clear. A doctor can find the real cause.",
  unknown: "The answers do not name a symptom the model knows.",
  dangerous_first: "The most dangerous ones are listed first.",
  numbers: "The numbers compare the conditions this app knows. They are not the chance that you have the disease, and this is not a diagnosis.",
  likely: "Likely",
  possible: "Possible",
  less: "Less likely",
  fits: "Fits your answers: {list}.",
  doctor_to_see: "Doctor to see",
  after_emergency: "After the emergency, see a",
  book: "Book an appointment",
  near: "Find one near me on the map",
  hospitals: "Hospitals near me on the map",
  answers: "Answers",
  symptoms: "Symptoms",
  not_present: "Not present",
  now: "Happening now",
  new_check: "Start a new check",
  print: "Print or save as PDF",
  spoken_likely: "The most likely condition is {name}.",
  spoken_doctor: "The doctor to see is: {name}.",
  not_diagnosis: "This is not a diagnosis.",
  no_mic: "The microphone does not work in this browser. Use Chrome or Edge.",
  mic_blocked: "The microphone is blocked. Press the microphone sign next to the address bar and allow it.",
  mic_offline: "Turning speech into text needs the internet.",
  heard_nothing: "I heard nothing. Press again and speak.",
  any_now: "Is any of this happening now?",
  age_question: "How old is the person who is ill?",
  heard_age: "{n} years. If this is right, press Continue.",
  not_understood: "I did not understand. Say it again, or press a button.",
  what_to_do: "What to do",
  no_voice: "This computer has no voice for this language. Try the Edge browser.",
};
const CHILD = "Child doctor (paediatrician)";

export const language = () => (state.language in state.facts.languages ? state.language : "en");
export const languages = () => [["en", "English"], ...Object.entries(state.facts.languages).sort(([a], [b]) => (a < b ? 1 : -1)).map(([code, words]) => [code, words.name])];
const words = () => state.facts.languages[language()];

export function setLanguage(code) {
  state.language = code;
  localStorage.setItem("language", code);
  document.dispatchEvent(new Event("language"));
}

/** The text for a key, with {name} parts filled in. */
export function t(key, parts = {}) {
  const text = words()?.ui[key] ?? ENGLISH[key];
  return text.replace(/\{(\w+)\}/g, (_, name) => parts[name]);
}

/** The translation of a text on the other pages. English is the key, so a missing translation shows English. */
export const tr = (text) => state.facts?.languages[state.language]?.pages[text] ?? text;

export const adviceLines = (condition) => words()?.advice[condition.key] ?? condition.advice;
export const label = (key) => words()?.symptoms[key]?.[0] ?? state.facts.symptoms.find((symptom) => symptom.key === key)?.label ?? key;
export const areaName = (key) => words()?.areas[key] ?? state.facts.areas[key];
export const extraName = (key) => words()?.extra[key] ?? state.facts.extra[key];
export const conditionName = (key, english) => words()?.conditions[key] ?? english;
export const doctorName = (specialist, child) => words()?.specialists[child ? "child" : specialist] ?? (child ? CHILD : specialist);

export const specialistOptions = () => Object.fromEntries(Object.keys(state.facts.specialists).map((name) => [name, doctorName(name)]));

/** Why a result is urgent. Results that were saved before the app had languages have only the English text. */
export function reasonText(result, index) {
  const english = result.reasons[index];
  const key = result.reason_keys?.[index];
  if (!key || !words()) return english;
  const [kind, name] = key.split(":");
  if (kind === "sign") return label(name);
  if (kind === "extra") return extraName(name);
  if (kind === "fit") return words().reasons.can_fit.replace("{name}", conditionName(name, english));
  return words().reasons[name] ?? english;
}

/** All words that find a symptom in the search box, in every language. */
export const searchWords = (symptom) => [
  symptom.label, ...symptom.words, ...Object.values(state.facts.languages).flatMap((language) => language.symptoms[symptom.key] ?? []),
].join("\n").toLowerCase();
