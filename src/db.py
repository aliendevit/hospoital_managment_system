import os
import sqlite3
from typing import Any, Dict, List, Optional, Tuple

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "hms.sqlite")

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    age INTEGER NOT NULL,
    phone TEXT NOT NULL,
    doctor_number TEXT NOT NULL UNIQUE,
    specialty TEXT NOT NULL,
    max_patients INTEGER NOT NULL DEFAULT 100,
    password_hash BLOB,
    password_salt BLOB
);

CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    age INTEGER NOT NULL,
    phone TEXT NOT NULL,
    patient_number TEXT NOT NULL UNIQUE,
    disease TEXT NOT NULL,
    doctor_id INTEGER,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_doctors_specialty ON doctors(specialty);
CREATE INDEX IF NOT EXISTS idx_patients_disease ON patients(disease);
CREATE INDEX IF NOT EXISTS idx_patients_doctor_id ON patients(doctor_id);
"""

class DB:
    def __init__(self, path: str = DB_PATH):
        self.path = path
        self._ensure()

    def _ensure(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with sqlite3.connect(self.path) as con:
            con.executescript(SCHEMA)

    def connect(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON;")
        return con

    # ------------------------- Doctors -------------------------
    def create_doctor(self, data: Dict[str, Any]) -> int:
        with self.connect() as con:
            cur = con.execute(
                """
                INSERT INTO doctors(name,email,age,phone,doctor_number,specialty,max_patients,password_hash,password_salt)
                VALUES(:name,:email,:age,:phone,:doctor_number,:specialty,:max_patients,:password_hash,:password_salt)
                """,
                data,
            )
            return cur.lastrowid

    def update_doctor(self, doctor_id: int, fields: Dict[str, Any]) -> None:
        if not fields:
            return
        sets = ", ".join(f"{k} = :{k}" for k in fields)
        fields["id"] = doctor_id
        with self.connect() as con:
            con.execute(f"UPDATE doctors SET {sets} WHERE id = :id", fields)

    def delete_doctor(self, doctor_id: int) -> None:
        with self.connect() as con:
            con.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))

    def get_doctor(self, doctor_id: int) -> Optional[sqlite3.Row]:
        with self.connect() as con:
            cur = con.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,))
            return cur.fetchone()

    def get_doctor_by_email(self, email: str) -> Optional[sqlite3.Row]:
        with self.connect() as con:
            cur = con.execute("SELECT * FROM doctors WHERE email = ?", (email,))
            return cur.fetchone()

    def list_doctors(self) -> List[sqlite3.Row]:
        with self.connect() as con:
            cur = con.execute("SELECT * FROM doctors ORDER BY name")
            return cur.fetchall()

    def search_doctors_by_specialty(self, specialty: str) -> List[sqlite3.Row]:
        with self.connect() as con:
            cur = con.execute(
                "SELECT * FROM doctors WHERE LOWER(specialty) LIKE LOWER(?) ORDER BY name",
                (f"%{specialty}%",),
            )
            return cur.fetchall()

    def count_patients_for_doctor(self, doctor_id: int) -> int:
        with self.connect() as con:
            cur = con.execute("SELECT COUNT(*) FROM patients WHERE doctor_id = ?", (doctor_id,))
            return cur.fetchone()[0]

    # ------------------------- Patients -------------------------
    def create_patient(self, data: Dict[str, Any]) -> int:
        with self.connect() as con:
            cur = con.execute(
                """
                INSERT INTO patients(name,email,age,phone,patient_number,disease,doctor_id)
                VALUES(:name,:email,:age,:phone,:patient_number,:disease,:doctor_id)
                """,
                data,
            )
            return cur.lastrowid

    def update_patient(self, patient_id: int, fields: Dict[str, Any]) -> None:
        if not fields:
            return
        sets = ", ".join(f"{k} = :{k}" for k in fields)
        fields["id"] = patient_id
        with self.connect() as con:
            con.execute(f"UPDATE patients SET {sets} WHERE id = :id", fields)

    def delete_patient(self, patient_id: int) -> None:
        with self.connect() as con:
            con.execute("DELETE FROM patients WHERE id = ?", (patient_id,))

    def get_patient(self, patient_id: int) -> Optional[sqlite3.Row]:
        with self.connect() as con:
            cur = con.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
            return cur.fetchone()

    def list_patients(self) -> List[sqlite3.Row]:
        with self.connect() as con:
            cur = con.execute("SELECT * FROM patients ORDER BY name")
            return cur.fetchall()

    def search_patients_by_disease(self, disease: str) -> List[sqlite3.Row]:
        with self.connect() as con:
            cur = con.execute(
                "SELECT * FROM patients WHERE LOWER(disease) LIKE LOWER(?) ORDER BY name",
                (f"%{disease}%",),
            )
            return cur.fetchall()

    def assign_doctor(self, patient_id: int, doctor_id: int) -> None:
        with self.connect() as con:
            con.execute("UPDATE patients SET doctor_id = ? WHERE id = ?", (doctor_id, patient_id))