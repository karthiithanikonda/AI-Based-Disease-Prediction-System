"""Works out the likely conditions from the answers. It needs no machine learning package to run.

The model is a naive Bayes classifier. It stores how often each symptom appears with each condition.
Symptoms that the person did not mention are treated as unknown, not as absent.
"""

import json
import math
from pathlib import Path

from app.conditions import CONDITIONS

MODEL_FILE = Path(__file__).with_name("model.json")
SMOOTHING = 0.5
FLOOR = 0.02  # Anyone can have an unrelated symptom, so no symptom ever rules out a condition completely.
SMALL_SOURCE_SCALE = 0.6


def fit(rows, symptoms):
    """rows is a list of (condition, set of symptoms). Returns {condition: {symptom: probability}}.

    The second dataset lists nearly every symptom in every row, while people in the main dataset have about half.
    Its numbers are scaled down so that its conditions do not win just because of that.
    """
    seen = {}
    for condition, present in rows:
        seen.setdefault(condition, []).append(present)
    table = {}
    for condition, examples in sorted(seen.items()):
        total = len(examples) + 2 * SMOOTHING
        scale = SMALL_SOURCE_SCALE if CONDITIONS[condition].source.startswith("+") else 1
        table[condition] = {
            symptom: FLOOR + (1 - 2 * FLOOR) * scale * (sum(symptom in e for e in examples) + SMOOTHING) / total
            for symptom in symptoms
        }
    return table


class Predictor:
    def __init__(self, table):
        self.table = table

    @classmethod
    def load(cls):
        return cls(json.loads(MODEL_FILE.read_text(encoding="utf-8")))

    def predict(self, present, absent=()):
        """Returns [(condition, probability)], the most likely first. Common conditions start a little higher."""
        scores = {
            condition: math.log(CONDITIONS[condition].common)
            + sum(math.log(chance[s]) for s in present) + sum(math.log(1 - chance[s]) for s in absent)
            for condition, chance in self.table.items()
        }
        best = max(scores.values())
        weights = {condition: math.exp(score - best) for condition, score in scores.items()}
        total = sum(weights.values())
        return sorted(((c, w / total) for c, w in weights.items()), key=lambda item: -item[1])

    def supporting(self, condition, present):
        """The given symptoms that point to this condition, the strongest first."""
        chance = self.table[condition]
        return sorted((s for s in present if chance[s] >= 0.3), key=lambda s: -chance[s])

    def next_question(self, present, absent, skip=()):
        """The symptom whose answer would narrow down the result most, or None if nothing helps much."""
        ranked = [(c, p) for c, p in self.predict(present, absent)[:8] if p > 0.01]
        if len(ranked) < 2:
            return None
        used = {*present, *absent, *skip}
        best, best_gain = None, 0.05
        for symptom in next(iter(self.table.values())):
            if symptom in used:
                continue
            chances = [(p, self.table[c][symptom]) for c, p in ranked]
            total = sum(p for p, _ in chances)
            yes = sum(p * chance for p, chance in chances) / total
            gain = _entropy(yes) - sum(p * _entropy(chance) for p, chance in chances) / total
            if gain > best_gain:
                best, best_gain = symptom, gain
        return best


def _entropy(p):
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)
