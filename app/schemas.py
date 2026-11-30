from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal

Role = Literal["patient", "caregiver", "doctor"]

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    role: Role
    language: str = "hi-IN"

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class LanguageIn(BaseModel):
    language: str

class SummaryDraftIn(BaseModel):
    symptoms: str = Field(min_length=1, max_length=3000)
    duration: str = Field(default="Not reported", max_length=1000)
    severity: str = Field(default="Not reported", max_length=1000)
    other_details: str = Field(default="Not reported", max_length=2000)
    language: str = "hi-IN"
    ai_processing_consent: bool = False

class SummarySaveIn(BaseModel):
    summary: dict
    confirmed: bool = False

class ShareIn(BaseModel):
    recipient_email: EmailStr
    recipient_role: Literal["caregiver", "doctor"]
    consent: bool = False

class ReminderIn(BaseModel):
    prescription_id: int
    medication_name: str = Field(min_length=1, max_length=160)
    dosage: str = Field(min_length=1, max_length=160)
    instructions: str = Field(default="Not reported", max_length=500)
    times: list[str] = Field(min_length=1, max_length=6)
    confirmed_from_prescription: bool = False

class FacilityQuery(BaseModel):
    latitude: float
    longitude: float
    radius_m: int = Field(default=10000, ge=500, le=50000)
