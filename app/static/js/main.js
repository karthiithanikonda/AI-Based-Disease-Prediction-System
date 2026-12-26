/* Starts the app and shows the page that belongs to the address. */

import { accountPage, registerPage, signInPage } from "./account.js";
import { appointmentsPage, doctorsPage } from "./care.js";
import { checkPage } from "./check.js";
import { api, empty, h, state } from "./core.js";
import { aboutPage, adminPage, conditionsPage, historyPage } from "./pages.js";
import { language, tr } from "./language.js";
import { stopSpeech } from "./speech.js";

const content = document.getElementById("content");
const nav = document.getElementById("nav");
const menu = document.getElementById("menu");
const footer = document.querySelector("footer p");
const footerText = [footer.firstChild.textContent.trim(), ...footer.querySelectorAll("a")];

// address: [menu text, page, who can open it]
const PAGES = {
  "/": ["Check symptoms", () => checkPage(show), "all"],
  "/doctors": ["Find a doctor", doctorsPage, "all"],
  "/appointments": ["Appointments", appointmentsPage, "user"],
  "/history": ["My history", historyPage, "user"],
  "/conditions": ["Conditions", conditionsPage, "all"],
  "/about": ["How it works", aboutPage, "all"],
  "/admin": ["Administration", adminPage, "admin"],
  "/account": ["", accountPage, "user"],
  "/signin": ["", signInPage, "all"],
  "/register": ["", registerPage, "all"],
};
const may = (who) => who === "all" || (state.user && (who === "user" || state.user.role === who));

function show(page) {
  stopSpeech();
  content.replaceChildren(page);
  window.scrollTo(0, 0);
  content.focus({ preventScroll: true });
}

/** Open an address. Opening the same one again loads it fresh. */
export function go(address) {
  if (location.hash === address || (address === "#/" && !location.hash)) route();
  else location.hash = address;
}

function drawMenu(path) {
  const link = (address, text, extra = "") => h("a", { href: `#${address}`, class: extra, "aria-current": address === path ? "page" : null }, tr(text));
  nav.replaceChildren(
    ...Object.entries(PAGES).filter(([, [text, , who]]) => text && may(who)).map(([address, [text]]) => link(address, text)),
    state.user ? link("/account", state.user.name, "end") : link("/signin", "Sign in", "end"));
  menu.textContent = tr("Menu");
  footer.lang = language();
  footer.replaceChildren(tr(footerText[0]), " ", footerText[1], ` ${tr("or")} `, footerText[2], " ", tr("for an ambulance."));
  nav.lang = language();
  nav.classList.remove("open");
  menu.setAttribute("aria-expanded", "false");
}

let visit = 0;
async function route() {
  const [path, query] = (location.hash.slice(1) || "/").split("?");
  const [text, page, who] = PAGES[path] ?? ["", () => empty("Page not found", "This address does not exist.", h("a", { href: "#/" }, "Go to the start")), "all"];
  const number = (visit += 1);
  drawMenu(path);
  document.title = text ? `${text} - Disease Prediction System` : "Disease Prediction System";
  if (!may(who)) return go("#/signin");
  try {
    const node = await page(new URLSearchParams(query));
    if (number === visit) show(node);
  } catch (error) {
    if (error.status === 401) { state.user = null; return go("#/signin"); }
    show(empty("This page could not be opened", error.message, h("button", { type: "button", onclick: route }, "Try again")));
  }
}

menu.addEventListener("click", () => menu.setAttribute("aria-expanded", String(nav.classList.toggle("open"))));
document.querySelector(".skip").addEventListener("click", (event) => { event.preventDefault(); content.focus(); });

async function start() {
  try {
    [state.facts, state.user] = await Promise.all([
      api("facts"),
      api("me").catch((error) => { if (error.status === 401) return null; throw error; }),
    ]);
  } catch (error) {
    return show(empty("The app could not start", error.message, h("button", { type: "button", onclick: start }, "Try again")));
  }
  window.addEventListener("hashchange", route);
  document.addEventListener("language", () => drawMenu("/"));
  await route();
}
start();
