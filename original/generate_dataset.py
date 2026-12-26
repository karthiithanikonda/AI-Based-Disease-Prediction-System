
import csv
import random

random.seed(42)

# List of symptoms
SYMPTOMS = [
    "fever", "cough", "fatigue", "headache", "sore_throat",
    "runny_nose", "body_ache", "chills", "nausea", "vomiting",
    "diarrhea", "stomach_pain", "skin_rash", "joint_pain",
    "loss_of_appetite", "weight_loss", "yellow_skin", "dark_urine",
    "shortness_of_breath", "chest_pain", "dizziness"
]


# Symptoms related to each disease
DISEASE_SYMPTOMS = {
    "Common Cold": ["cough", "runny_nose", "sore_throat", "headache"],
    "Flu": ["fever", "cough", "body_ache", "chills", "fatigue", "headache"],
    "Malaria": ["fever", "chills", "headache", "nausea", "vomiting", "body_ache"],
    "Typhoid": ["fever", "stomach_pain", "loss_of_appetite", "headache", "fatigue"],
    "Dengue": ["fever", "headache", "joint_pain", "skin_rash", "nausea", "fatigue"],
    "Chicken Pox": ["fever", "skin_rash", "fatigue", "loss_of_appetite", "headache"],
    "Jaundice": ["yellow_skin", "dark_urine", "fatigue", "loss_of_appetite", "nausea"],
    "Pneumonia": ["fever", "cough", "chest_pain", "shortness_of_breath", "fatigue"],
    "Migraine": ["headache", "nausea", "dizziness", "fatigue"],
    "Diabetes": ["fatigue", "weight_loss", "dizziness", "loss_of_appetite"],
}

SAMPLES_PER_DISEASE = 40
# This function creates one patient record
def generate_row(disease):
    disease_symptoms = DISEASE_SYMPTOMS[disease] # Get the symptoms for the disease
    row = {}    # Initially all symptoms are set to 0
    for symptom in SYMPTOMS:
        row[symptom] = 0
    drop_count = random.choice([0, 0, 1, 1, 2]) # Randomly remove some symptoms
    symptoms = disease_symptoms.copy()
    random.shuffle(symptoms)
    symptoms = symptoms[:max(1, len(symptoms) - drop_count)]
    for symptom in symptoms: 
        row[symptom] = 1  # Set the selected symptoms to 1
    if random.random() < 0.15:  # This will add a random symptom 15% of the time
        random_symptom = random.choice(SYMPTOMS)
        row[random_symptom] = 1
    # Add the disease name
    row["disease"] = disease
    return row

# This is the main function
def main():
    rows = []
    # Create 40 records for every disease
    for disease in DISEASE_SYMPTOMS:
        for i in range(SAMPLES_PER_DISEASE):
            row = generate_row(disease)
            rows.append(row)
    random.shuffle(rows)  # Shuffle all the records

# Create the CSV file
    with open("dataset.csv", "w", newline="") as file:
        columns = SYMPTOMS+["disease"]
        writer = csv.DictWriter(file,fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print("dataset.csv created successfully!")
    print("Total rows:", len(rows))
    print("Number of symptoms:", len(SYMPTOMS))

# It will only run if this script is executed directly not if imported as a module
if __name__ == "__main__":
    main()