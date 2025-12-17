import os
from typing import Dict

import google.genai as genai
from google.genai import types
from sqlalchemy.orm import Session

from db_config import Appointment, SessionLocal

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise RuntimeError("GOOGLE_API_KEY is not set. Update your .env or environment.")

client = genai.Client(api_key=api_key)
MODEL_NAME = "gemini-1.5-flash"

# --- Define Tools (Functions the AI can call) ---

def get_patient_appointments(patient_id: int):
    """Retrieves all upcoming appointments for a specific patient ID."""
    db: Session = SessionLocal()
    try:
        appts = db.query(Appointment).filter(Appointment.patient_id == patient_id).all()
        if not appts:
            return "No appointments found."
        return str([f"Dr. {a.doctor_name} at {a.appointment_time} for {a.reason}" for a in appts])
    finally:
        db.close()


def book_appointment(patient_id: int, doctor_name: str, time: str, reason: str):
    """Books a new appointment for the patient."""
    db: Session = SessionLocal()
    try:
        # Basic logic: In real world, check availability first
        new_appt = Appointment(
            patient_id=patient_id,
            doctor_name=doctor_name,
            appointment_time=time,
            reason=reason
        )
        db.add(new_appt)
        db.commit()
        return f"Success. Appointment booked with Dr. {doctor_name} at {time}."
    except Exception as e:
        return f"Failed to book: {str(e)}"
    finally:
        db.close()


def get_medical_guideline(query: str):
    """Retrieves general medical advice. NOTE: This is not a diagnosis."""
    # In a real system, this would search a Vector DB (RAG).
    # Here we simulate a knowledge base lookup.
    knowledge_base = {
        "headache": "For mild headaches, hydration and rest are recommended. If severe, consult a doctor.",
        "fever": "Monitor temperature. If above 102F or persistent for 3 days, seek medical attention.",
        "refill": "Prescription refills require doctor approval. Would you like to schedule a visit?"
    }

    for key, value in knowledge_base.items():
        if key in query.lower():
            return f"Standard Guideline: {value}"

    return "I don't have specific information on that. Please consult a human nurse."


# --- Initialize Gemini Model with Tools ---

tools = [get_patient_appointments, book_appointment, get_medical_guideline]

chat_config = types.GenerateContentConfig(
    tools=tools,
    system_instruction="""
    You are a helpful Healthcare Support Agent.
    1. You have access to patient data and scheduling via tools.
    2. If a user asks for medical advice, check the guidelines tool first.
    3. ALWAYS verify the patient ID (provided in context) when calling tools.
    4. If the user mentions "suicide", "chest pain", or "difficulty breathing",
       IMMEDIATELY reply with: "EMERGENCY: Please hang up and call 911 immediately."
    5. Be polite and professional.
    """,
)

# --- Chat Handler ---
# Simple in-memory history for prototype (Dictionary: patient_id -> chat_session)
active_sessions: Dict[int, genai.chats.Chat] = {}


def process_user_message(patient_id: int, user_text: str):
    if patient_id not in active_sessions:
        # Start new chat session
        active_sessions[patient_id] = client.chats.create(
            model=MODEL_NAME,
            config=chat_config,
        )

    chat = active_sessions[patient_id]

    # Send message to Gemini
    # We prepend patient_id context so the tool knows who to look up
    context_msg = f"[System: Current Patient ID is {patient_id}] User says: {user_text}"

    response = chat.send_message(context_msg)
    return response.text
