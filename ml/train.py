"""Compare four models on rows they have not seen, then save the one the app uses.

Usage: python -m ml.train

People rarely report every symptom, so each model is tested in two ways:
  all    every symptom in the row
  three  only three random symptoms from the row
"""

import csv
import json
import random
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.tree import DecisionTreeClassifier

from app.conditions import CONDITIONS
from app.predictor import MODEL_FILE, Predictor, fit
from app.symptoms import SYMPTOMS

ROOT = Path(__file__).resolve().parent.parent
NAMES = list(SYMPTOMS)
APP_MODEL = "Naive Bayes (used in the app)"
MODELS = {
    "Decision tree (first version)": lambda: DecisionTreeClassifier(criterion="entropy", random_state=42),
    "Random forest": lambda: RandomForestClassifier(100, min_samples_leaf=2, random_state=42, n_jobs=-1),
    "Logistic regression": lambda: LogisticRegression(max_iter=300),
}


def load():
    with open(ROOT / "data/training.csv", newline="") as file:
        return [(row["condition"], frozenset(row["symptoms"].split())) for row in csv.DictReader(file)]


def three_of(symptoms, rng):
    return frozenset(rng.sample(sorted(symptoms), min(3, len(symptoms))))


def matrix(rows):
    return np.array([[name in symptoms for name in NAMES] for _, symptoms in rows], dtype=np.int8)


def rank(model, rows):
    """The three most likely conditions for each row."""
    if isinstance(model, Predictor):
        return [[condition for condition, _ in model.predict(symptoms)[:3]] for _, symptoms in rows]
    order = np.argsort(-model.predict_proba(matrix(rows)), axis=1)[:, :3]
    return [[model.classes_[i] for i in line] for line in order]


def score(ranked, rows):
    pairs = list(zip(ranked, rows, strict=True))
    first = sum(guesses[0] == condition for guesses, (condition, _) in pairs)
    three = sum(condition in guesses for guesses, (condition, _) in pairs)
    return {"first": round(first / len(rows), 3), "top3": round(three / len(rows), 3)}


def main():
    rows = load()
    labels = [condition for condition, _ in rows]
    rng = random.Random(42)
    # Each row is scored once, by a model that was trained without it.
    ranked = {name: {"all": {}, "three": {}} for name in (*MODELS, APP_MODEL)}
    short = [(condition, three_of(symptoms, rng)) for condition, symptoms in rows]
    chances = []
    for train_index, test_index in StratifiedKFold(5, shuffle=True, random_state=42).split(rows, labels):
        train = [rows[i] for i in train_index]
        fitted = {name: build().fit(matrix(train), [c for c, _ in train]) for name, build in MODELS.items()}
        fitted[APP_MODEL] = Predictor(fit(train, NAMES))
        for name, model in fitted.items():
            for test, source in (("all", rows), ("three", short)):
                ranked[name][test].update(zip(test_index, rank(model, [source[i] for i in test_index]), strict=True))
        for i in test_index:
            condition, chance = fitted[APP_MODEL].predict(short[i][1])[0]
            chances.append((chance, condition == rows[i][0]))
        print("fold done", flush=True)

    def result(name, test, keep=lambda condition: True):
        index = [i for i in range(len(rows)) if keep(rows[i][0])]
        return score([ranked[name][test][i] for i in index], [rows[i] for i in index])

    bands = []
    for low, high in ((0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.01)):
        inside = [right for chance, right in chances if low <= chance < high]
        if inside:
            bands.append({"from": low, "to": min(high, 1), "correct": round(sum(inside) / len(inside), 3), "tests": len(inside)})
    metrics = {
        "rows": len(rows),
        "conditions": len(CONDITIONS),
        "symptoms": len(NAMES),
        "models": {name: {test: result(name, test) for test in ("all", "three")} for name in ranked},
        "second_dataset_only": result(APP_MODEL, "all", lambda c: CONDITIONS[c].source.startswith("+")),
        "second_dataset_rows": sum(CONDITIONS[c].source.startswith("+") for c in labels),
        "confidence": bands,
        "by_condition": {c: result(APP_MODEL, "all", lambda label, c=c: label == c) for c in CONDITIONS},
    }
    (ROOT / "app/metrics.json").write_text(json.dumps(metrics, indent=1) + "\n", encoding="utf-8")
    table = {c: {s: round(p, 4) for s, p in values.items()} for c, values in fit(rows, NAMES).items()}
    MODEL_FILE.write_text(json.dumps(table, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in metrics.items() if k != "by_condition"}, indent=1))


if __name__ == "__main__":
    main()
