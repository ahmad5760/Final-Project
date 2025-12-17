import os
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- Models ---

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True)
    
    appointments = relationship("Appointment", back_populates="patient")

class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    doctor_name = Column(String)
    appointment_time = Column(String) # Keeping simple as string for prototype
    reason = Column(String)
    status = Column(String, default="Confirmed")
    
    patient = relationship("Patient", back_populates="appointments")

# --- Helper to Init DB ---
def init_db():
    Base.metadata.create_all(bind=engine)
    # Seed dummy data if empty
    db = SessionLocal()
    if not db.query(Patient).first():
        dummy = Patient(name="Ahmad Hassan", email="ahmad.hassan@example.com")
        db.add(dummy)
        db.commit()
        print("Database initialized with dummy patient 'Ahmad Hassan' (ID: 1)")
    db.close()

if __name__ == "__main__":
    init_db()