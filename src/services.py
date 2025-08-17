from __future__ import annotations

from typing import Dict, Any, List
from .validators import (
    validate_name, validate_email, validate_phone, validate_age,
    validate_specialty, validate_disease,
)
from .db import DB

class ServiceError(Exception):
    pass

class Services:
    def __init__(self, db: DB):
        self.db = db

    # --------------- Helpers ---------------
    @staticmethod
    def _ensure(ok_msg_tuple):
        ok, msg = ok_msg_tuple
        if not ok:
            raise ServiceError(msg)

    # --------------- Doctors ---------------
    def add_doctor(self, *, name: str, email: str, age: int, phone: str,
                   doctor_number: str, specialty: str, max_patients: int = 100) -> int:
        self._ensure(validate_name(name))
        self._ensure(validate_email(email))
        self._ensure(validate_phone(phone))
        self._ensure(validate_age(age))
        self._ensure(validate_specialty(specialty))
        if max_patients <= 0:
            raise ServiceError("max_patients must be positive")
        return self.db.create_doctor({
            "name": name.strip(),
            "email": email.strip().lower(),
            "age": int(age),
            "phone": phone.strip(),
            "doctor_number": doctor_number.strip(),
            "specialty": specialty.strip(),
            "max_patients": int(max_patients),
            "password_hash": None,
            "password_salt": None,
        })

    def edit_doctor(self, doctor_id: int, **fields):
        allowed = {"name", "email", "age", "phone", "doctor_number", "specialty", "max_patients"}
        update = {k: v for k, v in fields.items() if k in allowed}
        if "name" in update: self._ensure(validate_name(update["name"]))
        if "email" in update: self._ensure(validate_email(update["email"]))
        if "phone" in update: self._ensure(validate_phone(update["phone"]))
        if "age" in update: self._ensure(validate_age(update["age"]))
        if "specialty" in update: self._ensure(validate_specialty(update["specialty"]))
        if "max_patients" in update and int(update["max_patients"]) <= 0:
            raise ServiceError("max_patients must be positive")
        self.db.update_doctor(doctor_id, update)

    def delete_doctor(self, doctor_id: int):
        self.db.delete_doctor(doctor_id)

    def list_doctors(self) -> List[dict]:
        return [dict(r) for r in self.db.list_doctors()]

    def search_doctors_by_specialty(self, q: str) -> List[dict]:
        return [dict(r) for r in self.db.search_doctors_by_specialty(q)]

    # --------------- Patients ---------------
    def add_patient(self, *, name: str, email: str, age: int, phone: str,
                    patient_number: str, disease: str, doctor_id: int | None = None) -> int:
        self._ensure(validate_name(name))
        self._ensure(validate_email(email))
        self._ensure(validate_phone(phone))
        self._ensure(validate_age(age))
        self._ensure(validate_disease(disease))
        if doctor_id is not None:
            self._check_doctor_capacity_or_raise(doctor_id)
        return self.db.create_patient({
            "name": name.strip(),
            "email": email.strip().lower(),
            "age": int(age),
            "phone": phone.strip(),
            "patient_number": patient_number.strip(),
            "disease": disease.strip(),
            "doctor_id": doctor_id,
        })

    def edit_patient(self, patient_id: int, **fields):
        allowed = {"name", "email", "age", "phone", "patient_number", "disease", "doctor_id"}
        update = {k: v for k, v in fields.items() if k in allowed}
        if "name" in update: self._ensure(validate_name(update["name"]))
        if "email" in update: self._ensure(validate_email(update["email"]))
        if "phone" in update: self._ensure(validate_phone(update["phone"]))
        if "age" in update: self._ensure(validate_age(update["age"]))
        if "disease" in update: self._ensure(validate_disease(update["disease"]))
        if "doctor_id" in update and update["doctor_id"] is not None:
            self._check_doctor_capacity_or_raise(int(update["doctor_id"]))
        self.db.update_patient(patient_id, update)

    def delete_patient(self, patient_id: int):
        self.db.delete_patient(patient_id)

    def list_patients(self) -> List[dict]:
        return [dict(r) for r in self.db.list_patients()]

    def search_patients_by_disease(self, q: str) -> List[dict]:
        return [dict(r) for r in self.db.search_patients_by_disease(q)]

    def assign_doctor_to_patient(self, patient_id: int, doctor_id: int):
        self._check_doctor_capacity_or_raise(doctor_id)
        self.db.assign_doctor(patient_id, doctor_id)

    # --------------- Internal ---------------
    def _check_doctor_capacity_or_raise(self, doctor_id: int):
        row = self.db.get_doctor(doctor_id)
        if not row:
            raise ServiceError("Doctor not found")
        used = self.db.count_patients_for_doctor(doctor_id)
        if used >= int(row["max_patients"]):
            raise ServiceError(f"Doctor {row['name']} is at capacity ({used}/{row['max_patients']}).")