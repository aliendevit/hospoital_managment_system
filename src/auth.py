import os
import hashlib
from typing import Tuple
from .db import DB

ITERATIONS = 200_000

class Auth:
    def __init__(self, db: DB):
        self.db = db

    @staticmethod
    def _hash_password(password: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, ITERATIONS)

    def set_doctor_password(self, doctor_id: int, password: str) -> None:
        salt = os.urandom(16)
        pwd_hash = self._hash_password(password, salt)
        self.db.update_doctor(doctor_id, {"password_hash": pwd_hash, "password_salt": salt})

    def verify_doctor(self, email: str, password: str) -> Tuple[bool, int]:
        row = self.db.get_doctor_by_email(email)
        if not row or row["password_hash"] is None:
            return False, -1
        salt = row["password_salt"]
        pwd_hash = self._hash_password(password, salt)
        if pwd_hash == row["password_hash"]:
            return True, row["id"]
        return False, -1