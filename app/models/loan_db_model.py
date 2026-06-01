
from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class LoanRecord(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    gender = Column(String)
    married = Column(String)
    education = Column(String)
    prediction = Column(String)