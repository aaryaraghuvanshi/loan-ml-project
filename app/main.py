from fastapi import FastAPI
from pydantic import BaseModel
import joblib

from app.database import SessionLocal, engine
from app.models.loan_db_model import Base, LoanRecord

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Load ML model
model = joblib.load("app/ml/model.pkl")


class Loan(BaseModel):
    gender: str
    married: str
    education: str
    self_employed: str
    applicant_income: float
    loan_amount: float
    credit_history: float
    property_area: str


@app.get("/")
def home():
    return {
        "message": "Loan ML Project Running Successfully"
    }


@app.post("/predict")
def predict(loan: Loan):

    # Convert categorical values to numeric
    gender = 1 if loan.gender == "Male" else 0
    married = 1 if loan.married == "Yes" else 0
    education = 0 if loan.education == "Graduate" else 1
    self_employed = 1 if loan.self_employed == "Yes" else 0

    area_map = {
        "Rural": 0,
        "Semiurban": 1,
        "Urban": 2
    }

    property_area = area_map.get(loan.property_area, 0)

    # Prediction
    prediction = model.predict([[
        gender,
        married,
        education,
        self_employed,
        loan.applicant_income,
        loan.loan_amount,
        loan.credit_history,
        property_area
    ]])

    result = "Approved" if prediction[0] == 1 else "Rejected"

    # Save to database
    db = SessionLocal()

    loan_record = LoanRecord(
        gender=loan.gender,
        married=loan.married,
        education=loan.education,
        prediction=result
    )

    db.add(loan_record)
    db.commit()
    db.close()

    return {
        "prediction": result
    }


@app.get("/loans")
def get_loans():

    db = SessionLocal()

    loans = db.query(LoanRecord).all()

    result = []

    for loan in loans:
        result.append({
            "id": loan.id,
            "gender": loan.gender,
            "married": loan.married,
            "education": loan.education,
            "prediction": loan.prediction
        })

    db.close()

    return result


@app.put("/loans/{loan_id}")
def update_loan(loan_id: int, prediction: str):

    db = SessionLocal()

    loan = db.query(LoanRecord).filter(
        LoanRecord.id == loan_id
    ).first()

    if not loan:
        db.close()
        return {"message": "Loan not found"}

    loan.prediction = prediction

    db.commit()
    db.close()

    return {"message": "Updated Successfully"}


@app.delete("/loans/{loan_id}")
def delete_loan(loan_id: int):

    db = SessionLocal()

    loan = db.query(LoanRecord).filter(
        LoanRecord.id == loan_id
    ).first()

    if not loan:
        db.close()
        return {"message": "Loan not found"}

    db.delete(loan)

    db.commit()
    db.close()

    return {"message": "Deleted Successfully"}