/* Small helpers that every page uses. */

import { tr } from "./language.js";

/** Build an element: h("p", { class: "quiet" }, "Text", child). Text is never read as HTML. */
export function h(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else if (name === "value") node.value = value;
    else node.setAttribute(name, value === true ? "" : value);
  }
  node.append(...children.flat(3).filter((child) => child !== null && child !== undefined && child !== false));
  if (tag === "select" && props.value !== undefined) node.value = props.value;
  return node;
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export async function api(path, body, method = body === undefined ? "GET" : "POST") {
  let response;
  try {
    response = await fetch(`/api/${path}`, {
      method,
      headers: body === undefined ? {} : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError("The app is not running. Start it again with start.bat.", 0);
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new ApiError(typeof data.detail === "string" ? data.detail : "Something went wrong. Please try again.", response.status);
  return data;
}

/** What the whole app knows: facts from the server and the signed-in user. */
export const state = { facts: null, user: null, answers: null, result: null, language: localStorage.getItem("language") ?? "en" };

export const URGENCY = { emergency: "Emergency", soon: "See a doctor soon", routine: "Normal visit" };

let timer;
export function notify(text) {
  const box = document.getElementById("notice");
  box.textContent = tr(text);
  clearTimeout(timer);
  timer = setTimeout(() => (box.textContent = ""), 8000);
}

/** Run a click action with the button switched off, and show any error. */
export function action(work) {
  return async (event) => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
      await work(event);
    } catch (error) {
      notify(error.message);
    } finally {
      button.disabled = false;
    }
  };
}

export function field(text, input, hint) {
  const id = `f${Math.random().toString(36).slice(2)}`;
  input.id = id;
  if (hint) input.setAttribute("aria-describedby", `${id}h`);
  return h("div", { class: "field" }, h("label", { for: id }, text), input, hint && h("small", { id: `${id}h` }, hint));
}

export function options(values, empty) {
  const list = Array.isArray(values) ? values.map((value) => [value, value]) : Object.entries(values);
  return [empty !== undefined && h("option", { value: "" }, empty), ...list.map(([value, text]) => h("option", { value }, text))];
}

/** A form that sends its values to `work` and shows the error under the fields. */
export function form(button, work, ...fields) {
  const error = h("p", { class: "error", role: "alert" });
  const submit = h("button", { class: "primary" }, button);
  return h("form", {
    class: "stack form",
    onsubmit: async (event) => {
      event.preventDefault();
      error.textContent = "";
      submit.disabled = true;
      try {
        await work(event.target.elements);
      } catch (problem) {
        error.textContent = tr(problem.message);
      } finally {
        submit.disabled = false;
      }
    },
  }, fields, error, h("div", {}, submit));
}

/** The server sends saved times in UTC and appointment times as local clock times. */
export const savedDate = (text) =>
  new Date(`${text}Z`).toLocaleString(`${state.language}-IN`, { dateStyle: "medium", timeStyle: "short" });
export const visitDate = (text) =>
  new Date(text).toLocaleString(`${state.language}-IN`, { weekday: "short", day: "numeric", month: "short", year: "numeric", hour: "numeric", minute: "2-digit" });
export const clock = (text) => new Date(text).toLocaleTimeString(`${state.language}-IN`, { hour: "numeric", minute: "2-digit" });

export function mapsLink(specialist, city = "") {
  const words = city ? `${specialist} in ${city}` : `${specialist} near me`;
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(words)}`;
}

export function empty(title, text, ...actions) {
  return h("div", { class: "empty" }, h("h2", {}, title), h("p", {}, text), actions);
}
