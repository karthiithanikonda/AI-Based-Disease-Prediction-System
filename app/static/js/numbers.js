/* Reads an age or a length of time from speech in English, Telugu and Hindi. */

const list = (text) => text.split(" ");
const add = (map, words, start = 0, step = 1) => words.forEach((word, index) => map.set(word, start + index * step));

const WORDS = new Map();
add(WORDS, list("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen"));
add(WORDS, list("twenty thirty forty fifty sixty seventy eighty ninety hundred"), 20, 10);
add(WORDS, list("ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది పది పదకొండు పన్నెండు పదమూడు పద్నాలుగు పదిహేను పదహారు పదిహేడు పద్దెనిమిది పంతొమ్మిది"), 1);
add(WORDS, list("ఇరవై ముప్పై నలభై యాభై అరవై డెబ్బై ఎనభై తొంభై వంద"), 20, 10);
add(WORDS, list("ఒక a एक"), 1, 0);
// Hindi has its own word for each number up to 100.
add(WORDS, list(`शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस
बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस
चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ
साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी
अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे सौ`.replace(/\n/g, " ")));
WORDS.set("छः", 6).set("पाँच", 5).set("पन्द्रह", 15);

const UNITS = [
  [365, /^(years?|yrs?|సంవత్సర|ఏళ్|ఏడాది|साल|वर्ष)/],
  [30, /^(months?|నెల|महीन|माह)/],
  [7, /^(weeks?|వార|हफ्त|हफ़्त|सप्ताह)/],
  [1, /^(days?|రోజు|दिन)/],
];
const RECENT = /\b(today|yesterday|this morning|last night)\b|ఈ రోజు|ఈరోజు|నిన్న|ఇవాళ|आज|कल से/i;

/** Splits the text into words and turns number words and Indian digits into numbers. */
function tokens(text) {
  const plain = text.toLowerCase().replace(/[०-९౦-౯]/g, (digit) => digit.charCodeAt(0) % 16 - 6);
  const found = [];
  for (const word of plain.match(/\d+|[\p{L}\p{M}]+/gu) ?? []) {
    const value = /^\d/.test(word) ? Number(word) : WORDS.get(word) ?? word;
    const last = found.at(-1);
    // "twenty" and "five" belong together.
    if (typeof value === "number" && value > 0 && value < 10 && typeof last === "number" && last >= 20 && last < 100 && last % 10 === 0) found[found.length - 1] += value;
    else found.push(value);
  }
  return found;
}
const unit = (word) => typeof word === "string" && UNITS.find(([, pattern]) => pattern.test(word))?.[0];

/** The age in years, or null. A baby of some months is 0. */
export function readAge(text) {
  const words = tokens(text);
  const at = words.findIndex((word) => typeof word === "number");
  if (at < 0) return null;
  const size = unit(words[at + 1]);
  const age = size && size < 365 ? Math.floor((words[at] * size) / 365) : words[at];
  return age <= 120 ? age : null;
}

/** The number of days, or null. Without a word such as "days" or "weeks" it finds nothing. */
export function readDays(text) {
  const words = tokens(text);
  for (let index = 0; index < words.length - 1; index += 1) {
    const size = typeof words[index] === "number" && unit(words[index + 1]);
    if (size) return Math.min(words[index] * size, 3650);
  }
  return RECENT.test(text) ? 1 : null;
}

/** The choice in the "How long" list that fits a number of days. */
export const dayChoice = (days) => [60, 14, 8, 4].find((choice) => days >= { 60: 60, 14: 14, 8: 6, 4: 3 }[choice]) ?? 1;
