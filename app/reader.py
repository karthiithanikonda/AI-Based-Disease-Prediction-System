"""Finds symptoms in a sentence that somebody typed or spoke, in English, Telugu or Hindi.

It works without the internet. The words come from app/symptoms.py and app/languages.
"""

import json
import re
import unicodedata
from functools import cache
from pathlib import Path

from app.symptoms import SYMPTOMS

LANGUAGES = {
    file.stem: json.loads(file.read_text(encoding="utf-8")) for file in sorted((Path(__file__).parent / "languages").glob("*.json"))
}
INDIC = "\u0900-\u097f\u0c00-\u0c7f"

# Words that can stand inside a symptom: "my stomach is really paining", "पेट में बहुत दर्द".
FILLERS = ["a", "my", "the", "very", "really", "is", "are", "am", "so", "bad", "severe", "too", "much", "bit", "of", "in", "been", "getting", "i", "have", "has", "बहुत", "काफी", "थोड़ा", "थोड़ी", "तेज", "जोर", "का", "की", "के", "में", "से", "भी", "मेरे", "मेरा", "मेरी", "मुझे", "ज्यादा", "अचानक", "हल्का", "हल्की", "कोई", "చాలా", "బాగా", "కొంచెం", "కొద్దిగా", "తీవ్రమైన", "తీవ్రంగా", "ఎక్కువగా", "విపరీతమైన", "విపరీతంగా", "నాకు", "కూడా", "నా", "ఒకటే"]  # noqa: E501


def clean(text):
    """Lower case, without digits and signs, and with one spelling for letters that people write in two ways."""
    text = unicodedata.normalize("NFD", text.lower()).replace("’", "'").replace("।", ".")
    text = re.sub("[\u093c\u200b-\u200d]", "", text).replace("ँ", "ं").replace("ళ్ళ", "ళ్ల").replace("ఛ", "చ")
    for short, long in (("can't", "cannot"), ("can not", "cannot"), ("don't", "do not"), ("isn't", "is not")):
        text = text.replace(short, long)
    return " ".join(re.sub(f"[^a-z',.;\n{INDIC}]+", " ", text).split(" ")).strip()


def _phrases():
    for key, symptom in SYMPTOMS.items():
        words = [symptom.label, *symptom.words]
        words += [re.sub(r"\bpain$", form, w) for w in words if re.search(r"\bpain$", w) for form in ("paining", "hurts", "hurting")]
        for language in LANGUAGES.values():
            words += language["symptoms"][key]
        for word in words:
            yield re.sub(r"[,.;]", " ", clean(word)), key


# The longest first, so that "vomiting blood" is found before "vomiting".
PHRASES = sorted({(" ".join(phrase.split()), key) for phrase, key in _phrases()}, key=lambda item: (-len(item[0]), item))
FILLER = "|".join(re.escape(clean(word)) for word in FILLERS)
# "no fever or cough" denies both. A comma ends it: in "no fever, headache" the headache is there.
NO_BEFORE = re.compile(r"\b(?:no|not|without|never)\b(?:\s+(?:any|a|had|have|or|and|the|really|@\d+@))*\s*$")
# Telugu and Hindi say "no" after the symptom: "बुखार और खांसी नहीं है", "జ్వరం లేదు".
AND = "और|या|व|మరియు|లేదా|గానీ|కానీ|aur|ya"
NO_AFTER = re.compile(
    rf"^(?:\s+(?:भी|कोई|बिल्कुल|కూడా|అసలు|ఏమీ|{AND}))*(?:(?<=\s)(?:{AND})\s+@\d+@|\s+(?:{AND})\s+@\d+@|\s+(?:भी|కూడా|గానీ))*"
    r"\s+(?:नहीं|नही|नहि|ना|न|లేదు|లేవు|లేదండి|రాలేదు|లేకుండా|nahi|nahin|ledu)(?![\u0900-\u097f\u0c00-\u0c7fa-z])"
)


@cache
def _pattern(phrase):
    gap = rf"\s+(?:(?:{FILLER})\s+)*"
    body = gap.join(re.escape(word) for word in phrase.split())
    # Telugu and Hindi words change their endings.
    ending = "[\u0c00-\u0c7f]{0,8}" if re.search("[\u0c00-\u0c7f]", phrase) else "[\u0900-\u097f]{0,4}"
    return re.compile(rf"(?<![a-z@{INDIC}]){body}{ending}(?![a-z{INDIC}])")


def read_text(text):
    """Returns (symptoms the person has, symptoms the person says they do not have)."""
    text, found = clean(text), []
    for phrase, key in PHRASES:
        if phrase.split(" ", 1)[0] not in text:
            continue

        def mark(_, key=key):
            # Marks what was found, so that "burning stomach" is not read again as another symptom.
            found.append(key)
            return f"@{len(found) - 1}@"

        text = _pattern(phrase).sub(mark, text)
    present, absent = [], []
    for match in re.finditer(r"@(\d+)@", text):
        before = re.split(r"[.,;\n]|\bbut\b", text[: match.start()])[-1]
        denied = NO_BEFORE.search(before) or NO_AFTER.search(text[match.end() :])
        (absent if denied else present).append(found[int(match.group(1))])
    # Someone who says both is treated as having it, because that is safer.
    present = list(dict.fromkeys(present))
    return present, [key for key in dict.fromkeys(absent) if key not in present]
