import csv
from pathlib import Path

import pytest

from app.checker import DANGER_GROUPS, DANGER_SIGNS, EXTRA_SIGNS, check, predictor
from app.conditions import CONDITIONS, SPECIALISTS
from app.reader import LANGUAGES, read_text
from app.symptoms import AREAS, SYMPTOMS


def test_every_condition_has_a_doctor_and_advice():
    assert len(CONDITIONS) >= 100
    assert set(predictor.table) == set(CONDITIONS)
    for condition in CONDITIONS.values():
        assert condition.specialist in SPECIALISTS
        assert condition.urgency in ("routine", "soon", "emergency")
        assert condition.about and condition.advice
    assert {symptom.area for symptom in SYMPTOMS.values()} == set(AREAS)


@pytest.mark.parametrize(
    ("symptoms", "condition", "specialist"),
    [
        (["fever", "chills", "sweating", "headache", "body_ache"], "malaria", "General physician"),
        (["frequent_urination", "excessive_hunger", "weight_loss", "fatigue"], "diabetes", "Endocrinologist"),
        (["sneezing", "eye_itching", "runny_nose", "watery_eyes"], "hay_fever", "Allergist"),
        (["toothache", "gum_pain", "face_pain"], "tooth_decay", "Dentist"),
        (["knee_pain", "hip_pain", "joint_pain"], "osteoarthritis", "Orthopaedic doctor"),
        (["painful_urination", "frequent_urination", "lower_stomach_pain"], "urine_infection", "General physician"),
        (["pain_behind_eyes", "fever", "joint_pain", "skin_rash"], "dengue", "General physician"),
        (["ear_blocked", "hearing_loss", "ringing_ears"], None, "ENT specialist"),
    ],
)
def test_clear_cases(symptoms, condition, specialist):
    result = check(symptoms)
    assert result["specialist"] == specialist
    if condition:
        assert result["conditions"][0]["key"] == condition


@pytest.mark.parametrize("sign", DANGER_SIGNS)
def test_each_danger_sign_is_an_emergency_even_with_mild_symptoms(sign):
    result = check(["runny_nose", "sneezing", sign])
    assert result["urgency"] == "emergency"
    assert DANGER_SIGNS[sign] in result["reasons"]


def test_danger_groups_and_extra_signs():
    for group, reason in DANGER_GROUPS:
        assert reason in check(sorted(group))["reasons"]
    for sign in EXTRA_SIGNS:
        result = check([], extra=[sign])
        assert result["urgency"] == "emergency"
        assert result["conditions"] == []
        assert result["self_harm"] == (sign == "self_harm")


def test_mild_symptoms_are_not_an_emergency():
    assert check(["runny_nose", "sneezing"])["urgency"] == "routine"


def test_one_symptom_is_never_called_clear():
    result = check(["cough"])
    assert not result["clear"]
    assert result["specialist"] == "General physician"


def test_long_lasting_or_fever_at_a_risky_age_is_checked_sooner():
    mild = ["runny_nose", "sneezing"]
    assert check(mild, days=30)["urgency"] == "soon"
    assert check([*mild, "fever"], age=2)["urgency"] != "routine"


def test_no_lowers_a_condition():
    before = dict(predictor.predict(["fever", "headache"]))
    after = dict(predictor.predict(["fever", "headache"], ["sore_throat"]))
    assert after["flu"] < before["flu"]
    assert sum(after.values()) == pytest.approx(1)


def test_questions_are_new_and_stop():
    asked, present = [], ["fever", "headache"]
    while key := predictor.next_question(present, asked):
        assert key not in asked + present
        asked.append(key)
        assert len(asked) < len(SYMPTOMS)


@pytest.mark.parametrize(
    ("text", "present", "absent"),
    [
        ("I have fever and headache for 3 days, no cough", {"fever", "headache"}, {"cough"}),
        ("No fever or cough but my stomach hurts", {"stomach_pain"}, {"fever", "cough"}),
        ("no fever, headache", {"headache"}, {"fever"}),
        ("I can't breathe and pain in my chest", {"breathlessness", "chest_pain"}, set()),
        ("I can’t sleep", {"insomnia"}, set()),
        ("vomiting blood", {"vomiting_blood"}, set()),
        ("Not hungry, feeling TIRED", {"loss_of_appetite", "fatigue"}, set()),
        ("I don't have a rash", set(), {"skin_rash"}),
        ("I am not feeling well and my throat hurts", {"sore_throat"}, set()),
        ("hello doctor", set(), set()),
    ],
)
def test_reading_a_sentence(text, present, absent):
    found, denied = read_text(text)
    assert (set(found), set(denied)) == (present, absent)


def test_training_data_has_no_copies():
    with open(Path(__file__).parent.parent / "data/training.csv", newline="") as file:
        rows = [tuple(row) for row in csv.reader(file)]
    assert len(rows) == len(set(rows))


@pytest.mark.parametrize(
    ("text", "present", "absent"),
    [
        ("my stomach is paining and I am having loose motions", {"stomach_pain", "diarrhoea"}, set()),
        # Telugu
        ("నాకు జ్వరం, తలనొప్పి ఉన్నాయి, దగ్గు లేదు", {"fever", "headache"}, {"cough"}),
        ("నాకు మూడు రోజులుగా జ్వరం తలనొప్పి ఉన్నాయి దగ్గు లేదు", {"fever", "headache"}, {"cough"}),
        ("నాకు జ్వరంగా ఉంది", {"fever"}, set()),
        ("కడుపులో చాలా నొప్పిగా ఉంది వాంతులు అవుతున్నాయి", {"stomach_pain", "vomiting"}, set()),
        ("ఛాతీలో నొప్పి, ఊపిరి ఆడటం లేదు", {"chest_pain", "breathlessness"}, set()),
        ("గుండెల్లో నొప్పి చెమటలు పడుతున్నాయి", {"chest_pain", "sweating"}, set()),
        ("నిద్ర పట్టడం లేదు ఆకలి లేదు", {"insomnia", "loss_of_appetite"}, set()),
        ("మోకాళ్ళు నొప్పి, నడుము నొప్పి", {"knee_pain", "low_back_pain"}, set()),
        ("ఒంటిపై దద్దుర్లు దురద", {"skin_rash", "itching"}, set()),
        ("మూత్రంలో మంట", {"painful_urination"}, set()),
        # Hindi
        ("मुझे बुखार और सिर दर्द है, खांसी नहीं है", {"fever", "headache"}, {"cough"}),
        ("मुझे तीन दिन से बुखार है खाँसी नहीं है", {"fever"}, {"cough"}),
        ("बुखार और खांसी नहीं है", set(), {"fever", "cough"}),
        ("मेरे पेट में बहुत तेज़ दर्द हो रहा है और उल्टी हो रही है", {"stomach_pain", "vomiting"}, set()),
        ("सीने में दर्द है और साँस नहीं आ रही", {"chest_pain", "breathlessness"}, set()),
        ("सांस लेने में बहुत दिक्कत हो रही है", {"breathlessness"}, set()),
        ("नींद नहीं आती और भूख नहीं लगती", {"insomnia", "loss_of_appetite"}, set()),
        ("शरीर का एक तरफ का हिस्सा कमजोर है", {"one_side_weakness", "weakness"}, set()),
        ("चक्कर आ रहे हैं।घुटनों में दर्द है।", {"dizziness", "knee_pain"}, set()),
        ("पेशाब में जलन और बार-बार पेशाब", {"painful_urination", "frequent_urination"}, set()),
        # Written with English letters
        ("mujhe bukhar hai aur sir dard, khansi nahi hai", {"fever", "headache"}, {"cough"}),
        ("naaku jwaram undi, daggu ledu", {"fever"}, {"cough"}),
        # Something else
        ("నమస్కారం డాక్టర్ గారు", set(), set()),
        ("नमस्ते डॉक्टर साहब", set(), set()),
    ],
)
def test_reading_telugu_and_hindi(text, present, absent):
    found, denied = read_text(text)
    assert (set(found), set(denied)) == (present, absent)


@pytest.mark.parametrize("language", LANGUAGES)
def test_translations_are_complete(language):
    words = LANGUAGES[language]
    assert set(words["symptoms"]) == set(SYMPTOMS)
    assert set(words["conditions"]) == set(CONDITIONS)
    assert set(words["specialists"]) == {*SPECIALISTS, "child"}
    assert set(words["areas"]) == set(AREAS)
    assert set(words["extra"]) == set(EXTRA_SIGNS)
    assert {key: len(lines) for key, lines in words["advice"].items()} == {key: len(c.advice) for key, c in CONDITIONS.items()}
    assert {"+".join(sorted(group)) for group, _ in DANGER_GROUPS} <= set(words["reasons"])


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("key", SYMPTOMS)
def test_every_translated_word_is_understood(language, key):
    """Each word finds its own symptom. This also covers all the danger signs."""
    for word in LANGUAGES[language]["symptoms"][key]:
        if "," not in word:
            assert key in read_text(word)[0], word
