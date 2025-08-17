
import re
from typing import Tuple

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\+?[0-9]{7,15}$")

# Simple, Unicode-friendly name validator: letters, spaces, hyphens, apostrophes
ALLOWED_NAME_EXTRA = set(" -'")

def validate_name(name: str) -> Tuple[bool, str]:
    if not name or len(name.strip()) < 2:
        return False, "Name must be at least 2 characters."
    for ch in name:
        if not (ch.isalpha() or ch in ALLOWED_NAME_EXTRA):
            return False, "Name may contain only letters, spaces, hyphens, and apostrophes."
    return True, ""

def validate_email(email: str) -> Tuple[bool, str]:
    if not EMAIL_RE.match(email or ""):
        return False, "Invalid email address."
    return True, ""

def validate_phone(phone: str) -> Tuple[bool, str]:
    if not PHONE_RE.match(phone or ""):
        return False, "Phone must be digits with optional leading +, length 7–15."
    return True, ""

def validate_age(age: int) -> Tuple[bool, str]:
    try:
        a = int(age)
    except Exception:
        return False, "Age must be an integer."
    if not (0 <= a <= 120):
        return False, "Age must be between 0 and 120."
    return True, ""

def validate_specialty(s: str) -> Tuple[bool, str]:
    if not s or len(s.strip()) < 2:
        return False, "Specialty must be at least 2 characters."
    return True, ""

def validate_disease(d: str) -> Tuple[bool, str]:
    if not d or len(d.strip()) < 2:
        return False, "Disease must be at least 2 characters."
    return True, ""