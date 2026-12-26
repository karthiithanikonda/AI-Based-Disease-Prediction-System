"""The conditions the model can suggest, the kind of doctor for each, and plain advice."""

from typing import NamedTuple


class Condition(NamedTuple):
    name: str
    specialist: str
    urgency: str  # "emergency" = go now, "soon" = within a day or two, "routine" = book a normal visit
    common: int  # 1 = less common, 2 = common, 3 = very common. A rough judgement, not a measured number.
    source: str  # Name in the main dataset. A leading "+" means the names come from the second dataset.
    about: str
    advice: tuple[str, ...]


SPECIALISTS = {
    "General physician": "Treats common illnesses and decides if you need a specialist.",
    "Allergist": "Allergies and reactions.",
    "Cardiologist": "Heart and blood pressure.",
    "Dentist": "Teeth and gums.",
    "Dermatologist": "Skin, hair and nails.",
    "ENT specialist": "Ear, nose, throat and balance.",
    "Endocrinologist": "Diabetes, thyroid and hormones.",
    "Eye doctor": "Eyes and vision.",
    "Gastroenterologist": "Stomach, bowel and liver.",
    "General surgeon": "Conditions that may need an operation.",
    "Gynaecologist": "Periods, pregnancy and women's health.",
    "Nephrologist": "Kidneys.",
    "Neurologist": "Brain, nerves and severe headaches.",
    "Orthopaedic doctor": "Bones, joints and spine.",
    "Psychiatrist": "Mental health.",
    "Pulmonologist": "Lungs and breathing.",
    "Rheumatologist": "Arthritis and joint inflammation.",
    "Urologist": "Bladder, urine and men's health.",
    "Vascular surgeon": "Veins and arteries.",
}

CONDITIONS = {
    "common_cold": Condition(
        "Common cold", "General physician", "routine", 3, "common cold",
        "A mild viral infection of the nose and throat. It usually clears in 7 to 10 days.",
        (
            "Rest and drink plenty of fluids.",
            "Antibiotics do not help a cold.",
            "See a doctor if it gets worse after a week.",
        ),
    ),
    "flu": Condition(
        "Flu (influenza)", "General physician", "soon", 3, "flu",
        "A viral infection that starts suddenly with fever, body aches and cough.",
        (
            "Rest, drink fluids and stay away from others.",
            "Older people, pregnant women and people with a long-term illness should call a doctor early.",
        ),
    ),
    "strep_throat": Condition(
        "Strep throat", "General physician", "soon", 2, "strep throat",
        "A bacterial throat infection with a sore throat and fever, often without a cough.",
        (
            "Ask for a throat test, because it may need antibiotics.",
            "Finish the full course if a doctor gives you antibiotics.",
        ),
    ),
    "tonsillitis": Condition(
        "Tonsillitis", "ENT specialist", "soon", 2, "tonsillitis",
        "Infected, swollen tonsils that make swallowing painful.",
        (
            "Drink warm fluids and rest your voice.",
            "If you cannot swallow your own saliva, go to hospital now.",
        ),
    ),
    "laryngitis": Condition(
        "Laryngitis", "ENT specialist", "routine", 2, "laryngitis",
        "A swollen voice box that makes the voice hoarse.",
        (
            "Rest your voice and avoid smoke.",
            "See a doctor if the voice is hoarse for more than three weeks.",
        ),
    ),
    "sinusitis": Condition(
        "Sinusitis", "ENT specialist", "routine", 3, "acute sinusitis",
        "Swollen passages around the nose, with a blocked nose and face pain.",
        (
            "Breathe in steam and drink fluids.",
            "See a doctor if it lasts more than ten days or the eye area swells.",
        ),
    ),
    "hay_fever": Condition(
        "Hay fever", "Allergist", "routine", 3, "seasonal allergies (hay fever)",
        "An allergy to pollen or dust that causes sneezing and itchy eyes.",
        (
            "Keep windows closed on dusty days.",
            "Wash your face when you come home.",
        ),
    ),
    "allergy": Condition(
        "Allergy", "Allergist", "soon", 2, "allergy",
        "The body reacts to something harmless, such as dust or a medicine.",
        (
            "Note what you ate or touched before it started.",
            "Swelling of the face or trouble breathing is an emergency.",
        ),
    ),
    "food_allergy": Condition(
        "Food allergy", "Allergist", "soon", 1, "food allergy",
        "The body reacts to a food such as peanuts, milk or shellfish.",
        (
            "Do not eat the food again until a doctor has checked you.",
            "Swelling of the face or trouble breathing is an emergency.",
        ),
    ),
    "drug_reaction": Condition(
        "Reaction to a medicine", "General physician", "soon", 1, "drug reaction",
        "An unwanted reaction to a medicine, often with a rash or itching.",
        (
            "Contact the doctor who prescribed the medicine today.",
            "Face swelling, blisters or trouble breathing is an emergency.",
        ),
    ),
    "bronchitis": Condition(
        "Bronchitis", "General physician", "soon", 2, "acute bronchitis",
        "Swollen airways that cause a cough, often after a cold.",
        (
            "Rest and drink fluids, and stay away from smoke.",
            "See a doctor if you have a high fever or trouble breathing.",
        ),
    ),
    "asthma": Condition(
        "Asthma", "Pulmonologist", "soon", 2, "asthma",
        "Narrowed airways that cause cough, wheeze and shortness of breath.",
        (
            "Use your prescribed inhaler if you have one.",
            "Stay away from smoke and dust.",
            "If you cannot speak a full sentence, call an ambulance.",
        ),
    ),
    "copd": Condition(
        "COPD (long-term lung disease)", "Pulmonologist", "soon", 1, "chronic obstructive pulmonary disease (copd)",
        "Lasting damage to the lungs, mostly from smoking or smoke indoors.",
        (
            "Stop smoking and avoid cooking smoke.",
            "Worse breathing than usual needs a doctor today.",
        ),
    ),
    "pneumonia": Condition(
        "Pneumonia", "Pulmonologist", "soon", 2, "pneumonia",
        "An infection that fills part of the lungs and makes breathing harder.",
        (
            "See a doctor today. You may need a chest X-ray.",
            "Trouble breathing, blue lips or confusion is an emergency.",
        ),
    ),
    "pneumothorax": Condition(
        "Collapsed lung", "Pulmonologist", "emergency", 1, "pneumothorax",
        "Air leaks around a lung and presses on it, often with sudden chest pain.",
        (
            "Go to hospital now.",
            "Do not travel by air.",
        ),
    ),
    "pulmonary_embolism": Condition(
        "Blood clot in the lung", "Pulmonologist", "emergency", 1, "pulmonary embolism",
        "A clot blocks blood flow in the lung and can be life-threatening.",
        (
            "Call an ambulance now.",
            "Tell them about recent operations, long trips or a swollen leg.",
        ),
    ),
    "sleep_apnoea": Condition(
        "Sleep apnoea", "Pulmonologist", "routine", 1, "obstructive sleep apnea (osa)",
        "Breathing stops for short times during sleep, so you feel tired in the day.",
        (
            "Sleep on your side and avoid alcohol at night.",
            "Do not drive when you feel sleepy.",
        ),
    ),
    "heart_attack": Condition(
        "Heart attack", "Cardiologist", "emergency", 1, "heart attack",
        "Blood flow to part of the heart is blocked. Every minute matters.",
        (
            "Call an ambulance now. Do not drive yourself.",
            "Sit down, rest and loosen tight clothes.",
        ),
    ),
    "angina": Condition(
        "Angina", "Cardiologist", "emergency", 1, "angina",
        "The heart gets too little blood, which causes chest pain, often during effort.",
        (
            "New chest pain, or pain at rest, needs an ambulance.",
            "Stop what you are doing and sit down.",
        ),
    ),
    "heart_failure": Condition(
        "Heart failure", "Cardiologist", "soon", 1, "heart failure",
        "The heart pumps too weakly, so fluid collects in the lungs and legs.",
        (
            "See a doctor today.",
            "Eat less salt and sleep with your head raised.",
        ),
    ),
    "atrial_fibrillation": Condition(
        "Irregular heartbeat (atrial fibrillation)", "Cardiologist", "soon", 1, "atrial fibrillation",
        "The heart beats unevenly, which raises the risk of a stroke.",
        (
            "Ask for an ECG.",
            "Chest pain or fainting is an emergency.",
        ),
    ),
    "high_blood_pressure": Condition(
        "High blood pressure", "Cardiologist", "soon", 2, "+Hypertension",
        "Blood pushes too hard against the vessel walls. It often has no symptoms.",
        (
            "Have your blood pressure measured.",
            "Eat less salt.",
            "Do not stop blood pressure tablets by yourself.",
        ),
    ),
    "dvt": Condition(
        "Blood clot in the leg", "Vascular surgeon", "emergency", 1, "deep vein thrombosis (dvt)",
        "A clot in a deep vein, often with one swollen, painful leg.",
        (
            "Go to hospital today, because the clot can move to the lungs.",
            "Do not massage the leg.",
        ),
    ),
    "varicose_veins": Condition(
        "Varicose veins", "Vascular surgeon", "routine", 1, "varicose veins",
        "Enlarged veins in the legs that can ache and swell.",
        (
            "Raise your legs when you rest and avoid standing for long.",
        ),
    ),
    "stroke": Condition(
        "Stroke", "Neurologist", "emergency", 1, "stroke",
        "Part of the brain loses its blood supply. Fast treatment saves life and movement.",
        (
            "Call an ambulance now and note the time it started.",
            "Give no food, drink or medicine.",
        ),
    ),
    "meningitis": Condition(
        "Meningitis", "Neurologist", "emergency", 1, "meningitis",
        "A serious infection around the brain, with fever, headache and a stiff neck.",
        (
            "Go to hospital now. Do not wait for a rash.",
        ),
    ),
    "migraine": Condition(
        "Migraine", "Neurologist", "routine", 3, "migraine",
        "Strong headaches that often come with nausea or changes in vision.",
        (
            "Rest in a dark, quiet room.",
            "Write down what you ate and did before each attack.",
            "A sudden, worst-ever headache is an emergency.",
        ),
    ),
    "tension_headache": Condition(
        "Tension headache", "General physician", "routine", 3, "tension headache",
        "A dull headache, often from stress, screens or poor sleep.",
        (
            "Rest your eyes, drink water and stretch your neck.",
            "See a doctor if you need painkillers more than twice a week.",
        ),
    ),
    "concussion": Condition(
        "Concussion", "Neurologist", "emergency", 1, "concussion",
        "A brain injury after a hit to the head.",
        (
            "After a head injury with vomiting, confusion or fainting, go to hospital now.",
            "Do not play sports until a doctor agrees.",
        ),
    ),
    "epilepsy": Condition(
        "Epilepsy", "Neurologist", "soon", 1, "epilepsy",
        "Repeated fits caused by sudden bursts of activity in the brain.",
        (
            "A first fit, or one longer than five minutes, needs an ambulance.",
            "Do not drive or swim alone until a doctor has checked you.",
        ),
    ),
    "multiple_sclerosis": Condition(
        "Multiple sclerosis", "Neurologist", "soon", 1, "multiple sclerosis",
        "The body attacks the covering of its own nerves.",
        (
            "Write down each symptom and how long it lasted.",
        ),
    ),
    "parkinson": Condition(
        "Parkinson's disease", "Neurologist", "routine", 1, "parkinson disease",
        "A slow brain disease with shaking, stiffness and slow movement.",
        (
            "Keep active and remove things you could trip on at home.",
        ),
    ),
    "dementia": Condition(
        "Dementia", "Neurologist", "routine", 1, "dementia",
        "Memory and thinking get worse over time, mostly in older people.",
        (
            "Bring a family member to the visit.",
            "Sudden confusion is different and is an emergency.",
        ),
    ),
    "bells_palsy": Condition(
        "Bell's palsy", "Neurologist", "soon", 1, "bell palsy",
        "One side of the face becomes weak because a nerve is swollen.",
        (
            "A weak face can also be a stroke, so get checked right away.",
            "Protect the eye if it does not close.",
        ),
    ),
    "restless_legs": Condition(
        "Restless legs", "Neurologist", "routine", 1, "restless leg syndrome",
        "A strong urge to move the legs, mostly at night.",
        (
            "Cut down on tea and coffee in the evening.",
            "Ask for an iron blood test.",
        ),
    ),
    "vertigo": Condition(
        "Positional vertigo (BPPV)", "ENT specialist", "routine", 2, "benign paroxysmal positional vertical (bppv)",
        "Short spells of spinning when the head moves, caused by tiny crystals in the inner ear.",
        (
            "Get up slowly and sit down when a spell starts.",
            "Do not drive or climb while you feel dizzy.",
        ),
    ),
    "menieres": Condition(
        "Meniere's disease", "ENT specialist", "routine", 1, "meniere disease",
        "An inner ear problem with spinning, ringing and hearing loss.",
        (
            "Lie down during an attack.",
            "Eating less salt can help.",
        ),
    ),
    "ear_infection": Condition(
        "Middle ear infection", "ENT specialist", "soon", 2, "otitis media",
        "An infection behind the eardrum, common in children.",
        (
            "Do not put drops in the ear unless a doctor agrees.",
            "Swelling behind the ear needs a doctor today.",
        ),
    ),
    "swimmers_ear": Condition(
        "Outer ear infection", "ENT specialist", "routine", 1, "otitis externa (swimmer's ear)",
        "An infection of the ear canal, often after water gets in.",
        (
            "Keep the ear dry.",
            "Do not use cotton buds.",
        ),
    ),
    "ear_wax": Condition(
        "Ear wax blockage", "ENT specialist", "routine", 2, "ear wax impaction",
        "Hard wax blocks the ear and reduces hearing.",
        (
            "Do not use cotton buds or pins.",
            "A doctor can remove it quickly.",
        ),
    ),
    "oral_thrush": Condition(
        "Oral thrush", "General physician", "routine", 1, "oral thrush (yeast infection)",
        "A yeast infection with white patches in the mouth.",
        (
            "Rinse your mouth after using an inhaler.",
            "Ask if you need a blood sugar test.",
        ),
    ),
    "tooth_decay": Condition(
        "Tooth decay", "Dentist", "routine", 3, "dental caries",
        "A hole in a tooth caused by acid from sugar.",
        (
            "Brush twice a day and cut down on sweets.",
        ),
    ),
    "tooth_abscess": Condition(
        "Tooth abscess", "Dentist", "soon", 1, "tooth abscess",
        "A pocket of pus at the root of a tooth.",
        (
            "See a dentist today or tomorrow.",
            "Fever with a swollen face or neck is an emergency.",
        ),
    ),
    "gum_disease": Condition(
        "Gum disease", "Dentist", "routine", 2, "gum disease",
        "Infected gums that bleed and slowly loosen the teeth.",
        (
            "Brush gently along the gums and clean between the teeth.",
            "Stop smoking or chewing tobacco.",
        ),
    ),
    "conjunctivitis": Condition(
        "Pink eye (conjunctivitis)", "Eye doctor", "soon", 3, "conjunctivitis",
        "A red, sticky eye. The viral and bacterial types spread easily.",
        (
            "Wash your hands and do not share towels.",
            "Do not wear contact lenses.",
            "Pain or poor vision needs a doctor today.",
        ),
    ),
    "stye": Condition(
        "Stye", "Eye doctor", "routine", 2, "stye",
        "A painful lump on the eyelid from a blocked gland.",
        (
            "Hold a warm, clean cloth on it several times a day.",
            "Do not squeeze it.",
        ),
    ),
    "cataract": Condition(
        "Cataract", "Eye doctor", "routine", 1, "cataract",
        "The lens of the eye becomes cloudy, mostly in older people.",
        (
            "A short operation can restore sight.",
            "Avoid driving at night if lights look blurred.",
        ),
    ),
    "glaucoma": Condition(
        "Acute glaucoma", "Eye doctor", "emergency", 1, "acute glaucoma",
        "Pressure rises suddenly in the eye and can cause blindness.",
        (
            "Go to an eye hospital now.",
        ),
    ),
    "gastroenteritis": Condition(
        "Stomach infection (gastroenteritis)", "General physician", "soon", 3, "infectious gastroenteritis",
        "An infection that causes vomiting and loose motions.",
        (
            "Take small, frequent sips of ORS.",
            "Get help quickly if there is blood in the stool, very little urine or unusual sleepiness.",
        ),
    ),
    "gastritis": Condition(
        "Gastritis", "Gastroenterologist", "routine", 2, "gastritis",
        "A swollen stomach lining that causes burning pain.",
        (
            "Avoid alcohol, smoking and very spicy food.",
            "Avoid painkillers such as ibuprofen.",
        ),
    ),
    "acid_reflux": Condition(
        "Acid reflux (GERD)", "Gastroenterologist", "routine", 3, "gastroesophageal reflux disease (gerd)",
        "Stomach acid comes back up and burns the food pipe.",
        (
            "Eat smaller meals and do not lie down for three hours after eating.",
            "Chest pain can also come from the heart, so have it checked.",
        ),
    ),
    "stomach_ulcer": Condition(
        "Stomach ulcer", "Gastroenterologist", "soon", 1, "gastroduodenal ulcer",
        "A sore in the lining of the stomach or upper bowel.",
        (
            "Avoid painkillers such as ibuprofen unless a doctor says so.",
            "Vomiting blood or black stool is an emergency.",
        ),
    ),
    "irritable_bowel": Condition(
        "Irritable bowel syndrome", "Gastroenterologist", "routine", 2, "irritable bowel syndrome",
        "Stomach cramps with constipation or loose motions that come and go.",
        (
            "Write down which foods make it worse.",
            "Weight loss or blood in the stool needs a check.",
        ),
    ),
    "crohns": Condition(
        "Crohn's disease", "Gastroenterologist", "soon", 1, "crohn disease",
        "Long-term inflammation of the bowel.",
        (
            "Keep a list of your symptoms and your weight.",
            "Severe pain or heavy bleeding is an emergency.",
        ),
    ),
    "ulcerative_colitis": Condition(
        "Ulcerative colitis", "Gastroenterologist", "soon", 1, "ulcerative colitis",
        "Long-term sores in the large bowel, with bloody loose motions.",
        (
            "See a doctor soon and drink enough fluids.",
            "Heavy bleeding or fever is an emergency.",
        ),
    ),
    "constipation": Condition(
        "Constipation", "General physician", "routine", 3, "chronic constipation",
        "Hard stools that are difficult to pass.",
        (
            "Eat more fibre and drink more water.",
            "Vomiting with a swollen stomach is an emergency.",
        ),
    ),
    "piles": Condition(
        "Piles (haemorrhoids)", "General surgeon", "routine", 2, "hemorrhoids",
        "Swollen veins around the anus that can hurt, itch or bleed.",
        (
            "Eat more fibre and drink more water.",
            "Any bleeding should be checked by a doctor.",
        ),
    ),
    "appendicitis": Condition(
        "Appendicitis", "General surgeon", "emergency", 1, "appendicitis",
        "A swollen appendix, with pain that often moves to the lower right side.",
        (
            "Go to hospital now.",
            "Do not eat, drink or take a laxative.",
        ),
    ),
    "gallstones": Condition(
        "Gallstones", "General surgeon", "soon", 1, "gallstone",
        "Small stones in the gallbladder that cause pain under the right ribs.",
        (
            "Avoid fatty food.",
            "Pain with fever or yellow skin is an emergency.",
        ),
    ),
    "gallbladder_infection": Condition(
        "Swollen gallbladder (cholecystitis)", "General surgeon", "emergency", 1, "cholecystitis",
        "An inflamed gallbladder, often from a stone.",
        (
            "Go to hospital today, above all if you have a fever.",
        ),
    ),
    "pancreatitis": Condition(
        "Acute pancreatitis", "Gastroenterologist", "emergency", 1, "acute pancreatitis",
        "A suddenly inflamed pancreas with strong pain in the upper stomach.",
        (
            "Go to hospital now.",
            "Do not eat or drink alcohol.",
        ),
    ),
    "groin_hernia": Condition(
        "Groin hernia", "General surgeon", "routine", 1, "inguinal hernia",
        "Part of the bowel pushes through a weak spot in the groin.",
        (
            "Avoid lifting heavy things.",
            "A hard, painful lump with vomiting is an emergency.",
        ),
    ),
    "alcohol_liver": Condition(
        "Alcohol-related liver disease", "Gastroenterologist", "soon", 1, "alcoholic liver disease",
        "Liver damage caused by heavy drinking.",
        (
            "Avoid alcohol. If you drink every day, ask a doctor how to stop safely.",
            "Confusion or vomiting blood is an emergency.",
        ),
    ),
    "viral_hepatitis": Condition(
        "Viral hepatitis (A to E)", "Gastroenterologist", "soon", 1, "+hepatitis A,Hepatitis B,Hepatitis C,Hepatitis D,Hepatitis E",
        "A liver infection from unsafe food and water, or from blood. Only a blood test can tell the type.",
        (
            "Ask for a hepatitis blood test.",
            "Avoid alcohol and do not share razors or needles.",
            "If you are pregnant, see a doctor today.",
        ),
    ),
    "jaundice": Condition(
        "Jaundice", "Gastroenterologist", "soon", 1, "+Jaundice",
        "Yellow skin and eyes. It is a sign of another problem, often in the liver.",
        (
            "Ask for a liver function test.",
            "Avoid alcohol and unprescribed medicines.",
        ),
    ),
    "urine_infection": Condition(
        "Urinary tract infection", "General physician", "soon", 3, "urinary tract infection",
        "An infection of the bladder or urine passage.",
        (
            "Drink plenty of water.",
            "Fever, back pain or pregnancy means you should see a doctor today.",
        ),
    ),
    "kidney_infection": Condition(
        "Kidney infection", "Urologist", "soon", 1, "pyelonephritis",
        "A bladder infection that has moved up to the kidneys.",
        (
            "See a doctor today, because it needs antibiotics.",
            "Vomiting or shaking chills is an emergency.",
        ),
    ),
    "kidney_stone": Condition(
        "Kidney stone", "Urologist", "soon", 2, "kidney stone",
        "A small, hard stone that causes strong pain in the side.",
        (
            "Drink plenty of water.",
            "Pain with fever, or no urine at all, is an emergency.",
        ),
    ),
    "kidney_failure": Condition(
        "Kidney failure", "Nephrologist", "soon", 1, "kidney failure",
        "The kidneys no longer clean the blood well.",
        (
            "See a doctor today and take a list of your medicines.",
            "Avoid painkillers such as ibuprofen.",
        ),
    ),
    "enlarged_prostate": Condition(
        "Enlarged prostate", "Urologist", "routine", 1, "benign prostatic hyperplasia (bph)",
        "A larger prostate that slows the urine. It is common in older men.",
        (
            "Drink less in the evening.",
            "If you cannot pass urine at all, go to hospital now.",
        ),
    ),
    "prostatitis": Condition(
        "Prostatitis", "Urologist", "soon", 1, "prostatitis",
        "A swollen or infected prostate with pain low in the pelvis.",
        (
            "Drink plenty of water.",
            "Fever with trouble passing urine needs a doctor today.",
        ),
    ),
    "pcos": Condition(
        "Polycystic ovary syndrome (PCOS)", "Gynaecologist", "routine", 2, "polycystic ovarian syndrome (pcos)",
        "A hormone problem with irregular periods, acne or weight gain.",
        (
            "Regular exercise can help the periods.",
            "Ask for a blood sugar test.",
        ),
    ),
    "painful_periods": Condition(
        "Painful periods", "Gynaecologist", "routine", 2, "idiopathic painful menstruation",
        "Strong cramps during the period without another cause.",
        (
            "Hold something warm on your lower stomach.",
            "See a doctor if you miss work or college because of the pain.",
        ),
    ),
    "endometriosis": Condition(
        "Endometriosis", "Gynaecologist", "routine", 1, "endometriosis",
        "Tissue like the womb lining grows outside the womb and causes pain.",
        (
            "Write down when the pain comes in your cycle.",
        ),
    ),
    "fibroids": Condition(
        "Fibroids", "Gynaecologist", "routine", 1, "uterine fibroids",
        "Harmless growths in the womb that can cause heavy periods.",
        (
            "Ask for an iron blood test if your periods are heavy.",
        ),
    ),
    "pelvic_infection": Condition(
        "Pelvic infection (PID)", "Gynaecologist", "soon", 1, "pelvic inflammatory disease",
        "An infection of the womb and tubes.",
        (
            "See a doctor today, because it can affect fertility.",
            "Strong pain, fever or a possible pregnancy is an emergency.",
        ),
    ),
    "vaginal_thrush": Condition(
        "Vaginal thrush", "Gynaecologist", "routine", 2, "vaginal yeast infection",
        "A common yeast infection with itching and white discharge.",
        (
            "Wear loose cotton clothes and avoid scented soap.",
        ),
    ),
    "anaemia": Condition(
        "Iron-deficiency anaemia", "General physician", "soon", 3, "iron deficiency anemia",
        "Too little iron in the blood, so you feel weak and tired.",
        (
            "Ask for a blood count (CBC).",
            "Eat leafy greens, lentils, eggs or meat.",
        ),
    ),
    "diabetes": Condition(
        "Diabetes", "Endocrinologist", "soon", 2, "+Diabetes",
        "Blood sugar stays too high because the body lacks insulin or cannot use it well.",
        (
            "Ask for a fasting blood sugar and HbA1c test.",
            "Cut down on sugary drinks and sweets.",
            "Vomiting, deep breathing or confusion with high sugar is an emergency.",
        ),
    ),
    "low_blood_sugar": Condition(
        "Low blood sugar", "Endocrinologist", "soon", 1, "hypoglycemia",
        "Blood sugar drops too low, mostly in people who take diabetes medicine.",
        (
            "If awake and able to swallow, take sugar, juice or glucose now.",
            "If the person is confused or cannot swallow, call an ambulance and give nothing by mouth.",
        ),
    ),
    "overactive_thyroid": Condition(
        "Overactive thyroid", "Endocrinologist", "soon", 1, "+Hyperthyroidism",
        "The thyroid makes too much hormone, which speeds up the body.",
        (
            "Ask for a thyroid blood test (TSH).",
            "Cut down on tea and coffee if your heart is racing.",
        ),
    ),
    "underactive_thyroid": Condition(
        "Underactive thyroid", "Endocrinologist", "routine", 2, "+Hypothyroidism",
        "The thyroid makes too little hormone, which slows down the body.",
        (
            "Ask for a thyroid blood test (TSH).",
        ),
    ),
    "gout": Condition(
        "Gout", "Rheumatologist", "soon", 1, "gout",
        "Sharp crystals in a joint cause sudden pain, often in the big toe.",
        (
            "Rest the joint and drink water.",
            "Avoid alcohol and red meat.",
            "A hot joint with fever needs a doctor today.",
        ),
    ),
    "osteoarthritis": Condition(
        "Osteoarthritis", "Orthopaedic doctor", "routine", 2, "osteoarthritis",
        "Wear of the cushioning in the joints, often the knees and hips.",
        (
            "Gentle exercise and a healthy weight reduce the pain.",
        ),
    ),
    "rheumatoid_arthritis": Condition(
        "Rheumatoid arthritis", "Rheumatologist", "soon", 1, "rheumatoid arthritis",
        "The body attacks its own joints, often in both hands.",
        (
            "Early treatment protects the joints.",
            "Note how long the morning stiffness lasts.",
        ),
    ),
    "ankylosing_spondylitis": Condition(
        "Ankylosing spondylitis", "Rheumatologist", "routine", 1, "ankylosing spondylitis",
        "Long-term inflammation that makes the lower back stiff.",
        (
            "Stretch every day, because rest makes it worse.",
        ),
    ),
    "fibromyalgia": Condition(
        "Fibromyalgia", "Rheumatologist", "routine", 1, "fibromyalgia",
        "Pain all over the body with tiredness and poor sleep.",
        (
            "Keep regular sleep times and light exercise.",
        ),
    ),
    "neck_arthritis": Condition(
        "Neck wear (cervical spondylosis)", "Orthopaedic doctor", "routine", 2, "+Cervical spondylosis",
        "Wear in the neck bones and discs that can cause neck pain and dizziness.",
        (
            "Keep screens at eye level.",
            "See a doctor soon if your arms or legs become weak.",
        ),
    ),
    "slipped_disc": Condition(
        "Slipped disc", "Orthopaedic doctor", "soon", 1, "herniated disk",
        "A disc in the back presses on a nerve.",
        (
            "Keep moving gently and avoid lifting.",
            "Numbness between the legs or loss of bladder control is an emergency.",
        ),
    ),
    "sciatica": Condition(
        "Sciatica", "Orthopaedic doctor", "routine", 2, "sciatica",
        "Pain that runs from the lower back down one leg.",
        (
            "Keep moving gently and avoid sitting for long.",
            "Numbness between the legs or loss of bladder control is an emergency.",
        ),
    ),
    "tendinitis": Condition(
        "Tendinitis", "Orthopaedic doctor", "routine", 2, "tendinitis",
        "A swollen tendon, often after repeating the same movement.",
        (
            "Rest the area and use a cold pack for short times.",
        ),
    ),
    "carpal_tunnel": Condition(
        "Carpal tunnel syndrome", "Orthopaedic doctor", "routine", 1, "carpal tunnel syndrome",
        "A pressed nerve in the wrist that makes the fingers tingle.",
        (
            "Take breaks from typing and keep the wrist straight at night.",
        ),
    ),
    "heel_pain": Condition(
        "Heel pain (plantar fasciitis)", "Orthopaedic doctor", "routine", 1, "plantar fasciitis",
        "Pain under the heel, worst with the first steps in the morning.",
        (
            "Wear soft shoes and stretch your calf.",
        ),
    ),
    "acne": Condition(
        "Acne", "Dermatologist", "routine", 3, "acne",
        "Blocked and inflamed skin pores that cause pimples.",
        (
            "Wash gently twice a day.",
            "Do not squeeze pimples, because that leaves scars.",
        ),
    ),
    "eczema": Condition(
        "Eczema", "Dermatologist", "routine", 2, "eczema",
        "Dry, itchy skin that comes and goes.",
        (
            "Use a plain moisturiser every day.",
            "Avoid hot water and strong soap.",
        ),
    ),
    "contact_dermatitis": Condition(
        "Contact skin rash", "Dermatologist", "routine", 2, "contact dermatitis",
        "A rash from something that touched the skin, such as soap, metal or a plant.",
        (
            "Wash the skin and avoid what caused it.",
        ),
    ),
    "psoriasis": Condition(
        "Psoriasis", "Dermatologist", "routine", 1, "psoriasis",
        "A long-term condition with scaly skin patches. It does not spread to others.",
        (
            "Use a moisturiser every day.",
            "Tell the doctor if your joints also hurt.",
        ),
    ),
    "fungal_skin": Condition(
        "Fungal skin infection", "Dermatologist", "routine", 3, "fungal infection of the skin",
        "An infection such as ringworm, often in warm and damp areas.",
        (
            "Keep the area clean and dry.",
            "Do not share towels or clothes.",
            "Avoid steroid creams unless a doctor gives them.",
        ),
    ),
    "impetigo": Condition(
        "Impetigo", "Dermatologist", "soon", 1, "impetigo",
        "A skin infection with sores and yellow crusts, common in children.",
        (
            "Wash the sores gently and cover them.",
            "Do not share towels.",
        ),
    ),
    "scabies": Condition(
        "Scabies", "Dermatologist", "soon", 1, "scabies",
        "Tiny mites in the skin that cause strong itching, worst at night.",
        (
            "Everyone at home needs treatment at the same time.",
            "Wash clothes and bedding in hot water.",
        ),
    ),
    "shingles": Condition(
        "Shingles", "Dermatologist", "soon", 1, "shingles (herpes zoster)",
        "A painful rash with blisters on one side of the body.",
        (
            "See a doctor within three days, because the medicine works best early.",
            "A rash near the eye needs a doctor today.",
        ),
    ),
    "warts": Condition(
        "Warts", "Dermatologist", "routine", 1, "viral warts",
        "Small, rough skin growths caused by a virus.",
        (
            "Do not pick them, because they spread.",
        ),
    ),
    "insect_bite": Condition(
        "Insect bite", "General physician", "routine", 2, "insect bite",
        "A swollen, itchy spot after a bite or sting.",
        (
            "Wash it and use a cold pack.",
            "Trouble breathing or a swollen face is an emergency.",
            "After a dog, monkey or snake bite, go to hospital now.",
        ),
    ),
    "chickenpox": Condition(
        "Chickenpox", "General physician", "soon", 1, "+Chicken pox",
        "A viral infection with an itchy rash of spots and blisters. It spreads easily.",
        (
            "Stay at home until every blister has a crust.",
            "Keep nails short and do not scratch.",
            "Do not give aspirin to children.",
        ),
    ),
    "dengue": Condition(
        "Dengue", "General physician", "soon", 2, "+Dengue",
        "A viral infection spread by mosquitoes, with high fever and strong body pain.",
        (
            "Ask for a blood test today or tomorrow, and drink plenty of fluids.",
            "Avoid aspirin and ibuprofen, because they can cause bleeding.",
            "Bleeding, severe stomach pain or repeated vomiting is an emergency.",
        ),
    ),
    "malaria": Condition(
        "Malaria", "General physician", "soon", 1, "+Malaria",
        "An infection spread by mosquitoes, with fever, chills and sweating.",
        (
            "Get a malaria blood test today, because early treatment matters.",
            "Confusion or very little urine is an emergency.",
        ),
    ),
    "typhoid": Condition(
        "Typhoid", "General physician", "soon", 1, "+Typhoid",
        "A bacterial infection from unsafe food or water, with fever that lasts for days.",
        (
            "Ask for a blood test before starting any antibiotic.",
            "Drink only boiled or filtered water.",
        ),
    ),
    "tuberculosis": Condition(
        "Tuberculosis (TB)", "Pulmonologist", "soon", 1, "+Tuberculosis",
        "A lung infection that spreads through the air. A full course of medicine cures most people.",
        (
            "Ask for a TB test. It is free at government health centres in India.",
            "Cover your mouth when you cough and keep windows open.",
        ),
    ),
    "heat_exhaustion": Condition(
        "Heat exhaustion", "General physician", "soon", 1, "heat exhaustion",
        "The body gets too hot and loses too much water.",
        (
            "Move to a cool place, drink water or ORS and cool the skin.",
            "Confusion, fainting or very hot skin is an emergency.",
        ),
    ),
    "anxiety": Condition(
        "Anxiety", "Psychiatrist", "routine", 3, "anxiety",
        "Worry that is hard to control and affects daily life.",
        (
            "Talk to someone you trust and try slow breathing.",
            "Tele-MANAS gives free mental health support in India on 14416.",
        ),
    ),
    "panic_disorder": Condition(
        "Panic attacks", "Psychiatrist", "routine", 1, "panic disorder",
        "Sudden strong fear with a racing heart and short breath.",
        (
            "Breathe out slowly. An attack usually passes within minutes.",
            "The first attack can look like a heart problem, so have it checked.",
        ),
    ),
    "depression": Condition(
        "Depression", "Psychiatrist", "soon", 2, "depression",
        "Low mood or loss of interest that lasts for two weeks or more.",
        (
            "Talk to a doctor or someone you trust. Treatment works.",
            "Tele-MANAS gives free mental health support in India on 14416.",
        ),
    ),
    "bipolar": Condition(
        "Bipolar disorder", "Psychiatrist", "soon", 1, "bipolar disorder",
        "Periods of very high and very low mood.",
        (
            "Bring a family member to the visit.",
            "Tele-MANAS gives free mental health support in India on 14416.",
        ),
    ),
}
