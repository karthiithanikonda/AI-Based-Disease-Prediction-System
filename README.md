# AI-Based Disease Prediction System

A web app that takes your symptoms and shows the likely conditions, how urgent it is, and which kind of doctor to see.
You can then book an appointment. It covers **113 conditions**, **159 symptoms** and **19 types of doctor**.

> This is a student project. It does not give a diagnosis and does not replace a doctor. In an emergency in India,
> call 112 or 108.

![The result of a symptom check](docs/result.png)

## Features

- **Symptom checker:** write how you feel in your own words, or choose from a body figure and a search box.
- **Follow-up questions:** the app asks up to four questions that narrow down the result most.
- **Safety rules:** danger signs such as chest pain or trouble breathing show an emergency warning at once.
- **Which doctor to see:** every condition is linked to a specialist, with a map search for clinics near you.
- **Appointments:** choose a doctor and a free time. The doctor confirms it, sees the symptom check and writes notes.
- **Accounts:** patients, doctors and one administrator, who approves the doctors.
- **History:** every check is saved and can be printed or saved as a PDF.

## Start it

You need Python 3.11 or newer.

**Windows:** double-click `start.bat`. The browser opens at http://127.0.0.1:8030.

**Mac or Linux:**

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

The first account you create is the administrator. On the **Administration** page, press **Add sample doctors** to try
the booking. Sample doctors are not real people.

## How well it works

Each of the 26,550 examples was scored by a model that had not seen it (5-fold cross-validation).

| Model | All symptoms: first | All: in first three | Three symptoms: first | Three: in first three |
| --- | --- | --- | --- | --- |
| Decision tree (first version) | 73.2% | 75.7% | 48.7% | 54.9% |
| Random forest | 85.1% | 98.0% | 69.3% | 93.5% |
| Logistic regression | 88.0% | 98.5% | 71.1% | 94.2% |
| **Naive Bayes (used in the app)** | 86.6% | 98.1% | 69.8% | 93.9% |

"First" means the right condition was at the top. Naive Bayes is used because it is close to the best score, can
explain each answer, and can use a "no" as well as a "yes".

**Limits:** the examples were made by computer from statistics and are not patient records, so results with real
people will be lower. Twelve conditions, such as dengue and malaria, have only 5 to 31 examples each. The app has not
been tested in a clinic, and no doctor has reviewed the advice texts. See [data/README.md](data/README.md) for the sources.

## How it is built

| Part | Made with |
| --- | --- |
| Frontend | HTML, CSS and JavaScript, without a framework |
| Backend | Python, FastAPI |
| Database | SQLite through SQLAlchemy, saved in `health.db` |
| Model | Naive Bayes, trained and compared with scikit-learn |

```
app/        the server, the database, the safety rules, the model and the pages (app/static)
ml/         prepares the data, compares the models and trains the one in use
data/       the training data and where it comes from
tests/      automatic tests
original/   the first version of this project, a command line program with 10 diseases
```

Run the tests with `pip install -r requirements-dev.txt` and then `pytest`.

Passwords are stored as scrypt hashes, and only your own computer can open the app. The data stays in `health.db`.

The font is Atkinson Hyperlegible Next (SIL Open Font License, see `app/static/fonts`).
