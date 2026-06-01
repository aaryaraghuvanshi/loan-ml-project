import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib

df = pd.read_csv("data/loan_data_set.csv")

print(df.head())
print(df.columns)
print(df.dtypes)
encoder = LabelEncoder()

categorical_columns = [
    "Gender",
    "Married",
    "Education",
    "Self_Employed",
    "Property_Area",
    "Loan_Status"
]

for col in categorical_columns:
    df[col] = encoder.fit_transform(df[col])

X = df.drop("Loan_Status", axis=1)
y = df["Loan_Status"]

model = RandomForestClassifier()

model.fit(X, y)

joblib.dump(model, "app/ml/model.pkl")

print("Model saved successfully!")