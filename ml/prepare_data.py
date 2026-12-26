"""Build data/training.csv from two sources. See data/README.md for where they come from and their licence.

Usage: python -m ml.prepare_data "Disease and symptoms dataset.csv" dataset.csv

Exact copies are removed. Copies in both the training and the test part would make the accuracy look better than it is.
"""

import csv
import random
import sys
from pathlib import Path

from app.conditions import CONDITIONS
from app.symptoms import BY_SOURCE, SYMPTOMS

OUTPUT = Path(__file__).resolve().parent.parent / "data/training.csv"
ROWS_PER_CONDITION = 400
# Links in the source data that make no medical sense or point people in the wrong direction.
IGNORED = {
    "conjunctivitis": {"cough", "fever", "sore_throat"},
    "migraine": {"vision_loss"},
    "scabies": {"irregular_periods", "leg_swelling"},
    "tuberculosis": {"yellow_skin"},
    "vertigo": {"irregular_heartbeat"},
}


def main_rows(path):
    wanted = {c.source: key for key, c in CONDITIONS.items() if not c.source.startswith("+")}
    with open(path, newline="") as file:
        reader = csv.reader(file)
        columns = [BY_SOURCE.get(name) for name in next(reader)]
        for row in reader:
            if key := wanted.get(row[0]):
                yield key, {name for name, value in zip(columns, row, strict=True) if name and value == "1"}


def second_rows(path):
    wanted = {name: key for key, c in CONDITIONS.items() if c.source.startswith("+") for name in c.source[1:].split(",")}
    with open(path, newline="") as file:
        reader = csv.reader(file)
        next(reader)
        for disease, *names in reader:
            if key := wanted.get(disease.strip()):
                cleaned = (name.strip().replace(" ", "").replace("__", "_") for name in names)
                yield key, {BY_SOURCE[name] for name in cleaned if name in BY_SOURCE}


def main():
    grouped = {key: set() for key in CONDITIONS}
    for source in (main_rows(sys.argv[1]), second_rows(sys.argv[2])):
        for key, symptoms in source:
            if symptoms := frozenset(symptoms - IGNORED.get(key, set())):
                grouped[key].add(symptoms)
    rng = random.Random(42)
    rows = []
    for key, examples in grouped.items():
        if not examples:
            raise SystemExit(f"No data for {key}")
        ordered = sorted(" ".join(sorted(example)) for example in examples)
        rows += [(key, text) for text in rng.sample(ordered, min(ROWS_PER_CONDITION, len(ordered)))]
    rng.shuffle(rows)
    with open(OUTPUT, "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["condition", "symptoms"])
        writer.writerows(rows)
    used = {symptom for _, text in rows for symptom in text.split()}
    print(f"{len(rows)} rows, {len(grouped)} conditions, {len(used)} of {len(SYMPTOMS)} symptoms")
    print("Not used:", sorted(set(SYMPTOMS) - used))


if __name__ == "__main__":
    main()
