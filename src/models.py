from dataclasses import dataclass
from typing import Optional

@dataclass
class Person:
    name: str
    email: str
    age: int
    phone: str

@dataclass
class Patient(Person):
    patient_number: str
    disease: str
    doctor_id: Optional[int] = None  # assigned doctor

@dataclass
class Doctor(Person):
    doctor_number: str
    specialty: str
    max_patients: int = 100
    id: Optional[int] = None  # DB primary key convenience