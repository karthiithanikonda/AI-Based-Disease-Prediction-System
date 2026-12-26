import pandas as pd # Used for reading and working on the dataset
from sklearn.model_selection import train_test_split # Used to divide the dataset into training and testing the dataset
from sklearn.tree import DecisionTreeClassifier # Used to create the decision tree machine learning model
from sklearn.preprocessing import LabelEncoder # This is used to check the performance of the trained model on the test dataset
from sklearn.metrics import accuracy_score, classification_report

# This function loads the dataset and displays some basic information about it
def load_data():
    data=pd.read_csv("dataset.csv")
    print("Dataset loaded successfully")
    print("Dataset shape:", data.shape)
    print("\nFirst 5 rows:")
    print(data.head())
    return data

   # This function prepares the dataset by separating symptoms and diseases and converting disease names into numbers 
def prepare_data(data):
    x = data.iloc[:, :-1]
    y = data["disease"]
    encoder=LabelEncoder()
    y=encoder.fit_transform(y)
    print("\nData preprocessing completed")
    print("Number of symptoms:", x.shape[1])
    print("Number of diseases:", len(encoder.classes_))
    print("Diseases:", list(encoder.classes_))
    return x,y,encoder

# This function trains the model with the given data and finds its accuracy.
def train_model(X, y):
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model=DecisionTreeClassifier(criterion="entropy", random_state=42)
    model.fit(X_train, y_train)
    prediction=model.predict(X_test)
    accuracy=accuracy_score(y_test, prediction)
    print("\nModel training completed")
    print("Accuracy:", round(accuracy * 100, 2), "%")
    return model

# This function takes symptoms from the user and converts them into 0 and 1 values
def take_symptoms(symptoms):
    print("\nAvailable Symptoms:")
    for symptom in symptoms:
        print("-", symptom)
    user=input("\nEnter your symptoms separated by comma: ")
    user_symptoms = []
    for symptom in user.split(","):
        symptom=symptom.strip().lower().replace(" ", "_")
        if symptom!= "":
            user_symptoms.append(symptom)
    values=[]
    for symptom in symptoms:
        if symptom in user_symptoms:
            values.append(1)
        else:
            values.append(0)
    return user_symptoms,values

# This function predicts the disease and gives the confidence of the prediction
def predict(model, encoder, values, symptoms):
    testdata = pd.DataFrame([values], columns=symptoms)
    result=model.predict(testdata)
    disease=encoder.inverse_transform(result)[0]
    probability=model.predict_proba(testdata)[0]
    confidence=max(probability) * 100
    return disease,confidence

# This is the main function that runs the disease prediction program
def main():
    print("\n==========================================")
    print("    DISEASE PREDICTION SYSTEM")
    print("==========================================")
    data=load_data()
    X,y,encoder=prepare_data(data)
    symptoms=list(X.columns)
    model=train_model(X, y)
    while True:
        user_symptoms,values=take_symptoms(symptoms)
        valid=False
        for symptom in user_symptoms:
            if symptom in symptoms:
                valid=True
                break
        if not valid:
            print("\nPlease enter valid symptoms.")
            continue
        disease,confidence=predict(model,encoder,values,symptoms)
        print("\n==========================================")
        print("          PREDICTION")
        print("==========================================")
        print("Symptoms:",user_symptoms)
        print("Predicted Disease:",disease)
        print("Confidence:",round(confidence, 2),"%")
        print("==========================================")
        choice = input("\nDo you want to predict again?(y/n): ")
        if choice.lower() != "y":
            print("\nThank you!")
            break

# This starts the main function when the program is run    
if __name__ == "__main__":
    main()