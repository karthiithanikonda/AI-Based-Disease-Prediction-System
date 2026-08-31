import pandas as pd # Pandas is used for reading and working on the dataset
from sklearn.model_selection import train_test_split # Used to divide the dataset into training and testing the dataset
from sklearn.tree import DecisionTreeClassifier # Used to create the decision tree machine learning model
from sklearn.preprocessing import LabelEncoder # This is used to check the performance of the trained model on the test dataset
from sklearn.metrics import accuracy_score # This is used to check the performance of the trained model on the test dataset

def load_data():
    data = pd.read_csv("dataset.csv")
    print("Dataset loaded")
    print("Dataset shape:", data.shape)
    print(data.head())
    return data

# This function is used to load the dataset from the CSV file
# It also displays some basic information about the dataset.
def prepare_data(data):
    symptoms=list(data.columns[:-1])
    x=data[symptoms]
    y=data["disease"]
    encoder=LabelEncoder()
    y=encoder.fit_transform(y)
    print("\nNumber of symptoms:",len(symptoms))
    print("Number of diseases:",len(encoder.classes_))
    return x,y,encoder,symptoms

# This function is use to train the model using the training dataset and check its accuracy on the test dataset.
def train_model(x, y):
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42
    )
    model = DecisionTreeClassifier(
        criterion="entropy",
        random_state=42
    )
    model.fit(x_train, y_train)
    y_pred=model.predict(x_test)
    accuracy=accuracy_score(y_test, y_pred)
    print("\nModel trained successfully")
    print("Accuracy:", round(accuracy*100,2),"%")
    return model

# This function take the symptoms from the user and convert into a formate that can be given to a machine learning model 
def get_symptoms(symptoms):
    print("\navailable symptoms:")
    for i in range(len(symptoms)):
        print(i + 1, symptoms[i])
    userinput=input(
        "\nEnter symptoms separated by comma: "
    )
    entered = []
    for s in userinput.split(","):
        s = s.strip().lower().replace(" ", "_")
        if s:
            entered.append(s)
    input_data = []
    for symptom in symptoms:
        if symptom in entered:
            input_data.append(1)
        else:
            input_data.append(0)
    unknown = []
    for symptom in entered:
        if symptom not in symptoms:
            unknown.append(symptom)
    if unknown:
        print("Unknown symptoms:",unknown)
    return entered,input_data


def predict(model, encoder, input_data, symptoms): # This function is used to predict the disease
# Based on the symptoms entered by the user
    df=pd.DataFrame([input_data], columns=symptoms)
    result=model.predict(df)

    disease=encoder.inverse_transform(result)[0]
    probability=model.predict_proba(df)[0]
    confidence=max(probability)*100
    return disease,confidence


# This is the main function of the program. 
# It loads the dataset and train the model and predict the disease based on the symptoms entered by the user.
def main():
    print("\nAI Disease Prediction System")
    data=load_data()
    x,y,encoder,symptoms=prepare_data(data)
    model = train_model(x,y)
    while True:

        entered,input_data=get_symptoms(symptoms)
        if sum(input_data)==0:
            print("\nplease enter at least one valid symptom")
            continue
        disease, confidence = predict(
            model,
            encoder,
            input_data,
            symptoms
        )
        print("\nPrediction Result")
        print("symptoms:",entered)
        print("predicted Disease:",disease)
        print("confidence:", round(confidence, 2), "%")
        choice = input(
            "\nDo you want to predict again? (y/n): "
        )

        if choice.lower() != "y":
            print("Thank you!")
            break

# It check the program is being run directly
#  If the main function will be called
if __name__ == "__main__":
    main()
