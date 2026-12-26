"""Turns the answers into a result: likely conditions, how urgent it is, and which doctor to see.

The safety rules run on the symptoms themselves. They do not depend on what the model predicts.
"""

from app.conditions import CONDITIONS, SPECIALISTS
from app.predictor import Predictor

ORDER = ["routine", "soon", "emergency"]

# One of these alone means: get emergency help.
DANGER_SIGNS = {
    "chest_pain": "Chest pain",
    "chest_tightness": "A tight chest",
    "breathlessness": "Trouble breathing",
    "seizures": "A fit or seizure",
    "slurred_speech": "Slurred speech",
    "confusion": "Sudden confusion",
    "one_side_weakness": "Weakness on one side of the body",
    "vision_loss": "Sudden loss of vision",
    "vomiting_blood": "Vomiting blood",
    "coughing_blood": "Coughing up blood",
    "black_stool": "Black stool",
    "throat_swelling": "A swollen or tight throat",
    "fainting": "Fainting",
}
DANGER_GROUPS = [
    ({"fever", "stiff_neck"}, "Fever together with a stiff neck"),
    ({"allergic_reaction", "lip_swelling"}, "Swollen lips with an allergic reaction"),
    ({"skin_rash", "lip_swelling"}, "Swollen lips together with a rash"),
    ({"lip_swelling", "wheezing"}, "Swollen lips together with wheezing"),
    ({"palpitations", "sweating", "arm_pain"}, "A pounding heart with sweating and arm pain"),
]
# Asked on the page before the result, because the model has no data about them.
EXTRA_SIGNS = {
    "unconscious": "Cannot be woken up",
    "heavy_bleeding": "Bleeding that does not stop",
    "head_injury": "A hard hit to the head",
    "bite_poison": "A snake or animal bite, or swallowed poison",
    "self_harm": "Thoughts of ending your life or hurting yourself",
}
CLEAR = 0.3  # Below this chance the app does not name one main condition.

predictor = Predictor.load()


def level(chance):
    return "Likely" if chance >= 0.6 else "Possible" if chance >= CLEAR else "Less likely"


def check(symptoms, absent=(), extra=(), age=None, days=None):
    symptoms = list(dict.fromkeys(symptoms))
    ranked = predictor.predict(symptoms, absent) if symptoms else []
    # Conditions with a chance far below the first one only confuse people.
    shown = [(key, chance) for key, chance in ranked[:5] if chance >= max(0.03, ranked[0][1] / 6)]
    # Each reason is (key, English text). The page uses the key to show the reason in another language.
    reasons = [(f"extra:{sign}", EXTRA_SIGNS[sign]) for sign in extra]
    reasons += [(f"sign:{s}", DANGER_SIGNS[s]) for s in symptoms if s in DANGER_SIGNS]
    reasons += [("rule:" + "+".join(sorted(group)), reason) for group, reason in DANGER_GROUPS if group <= set(symptoms)]

    top, chance = ranked[0] if ranked else (None, 0)
    if reasons:
        # In an emergency the dangerous causes come first, even if another one scores a little higher.
        shown.sort(key=lambda item: CONDITIONS[item[0]].urgency != "emergency")
    clear = len(symptoms) >= 2 and chance >= CLEAR
    urgency = "emergency" if reasons else "routine"
    if not reasons:
        serious = [key for key, p in shown if CONDITIONS[key].urgency == "emergency" and p >= 0.15]
        if serious:
            urgency = "emergency" if CONDITIONS[top].urgency == "emergency" and clear else "soon"
            reasons = [(f"fit:{key}", f"These symptoms can fit: {CONDITIONS[key].name}") for key in serious]
        elif shown and CONDITIONS[top].urgency == "soon":
            urgency = "soon"
        if urgency == "routine":
            if age is not None and (age < 5 or age >= 65) and "fever" in symptoms:
                urgency, reasons = "soon", [("rule:age", "Fever in a small child or an older person should be checked early")]
            elif days is not None and days >= 14:
                urgency, reasons = "soon", [("rule:long", "It has lasted two weeks or more")]

    if clear:
        specialist = CONDITIONS[top].specialist
    else:
        # Not clear: a specialist only if most of the likely conditions belong to the same one.
        weights = {}
        for key, p in shown:
            name = CONDITIONS[key].specialist
            weights[name] = weights.get(name, 0) + p
        best = max(weights, key=weights.get, default="General physician")
        total = sum(weights.values())
        specialist = best if len(symptoms) >= 2 and weights[best] / total >= 0.6 else "General physician"
    child = age is not None and age < 14 and specialist == "General physician"

    return {
        "urgency": urgency,
        "reasons": [text for _, text in reasons],
        "reason_keys": [key for key, _ in reasons],
        "self_harm": "self_harm" in extra,
        "clear": clear,
        "specialist": specialist,
        "specialist_about": SPECIALISTS[specialist],
        "child": child,
        "conditions": [
            {
                "key": key,
                "name": CONDITIONS[key].name,
                "chance": round(p, 3),
                "level": level(p),
                "about": CONDITIONS[key].about,
                "advice": CONDITIONS[key].advice,
                "specialist": CONDITIONS[key].specialist,
                "urgency": CONDITIONS[key].urgency,
                "because": predictor.supporting(key, symptoms),
            }
            for key, p in shown
        ],
    }
