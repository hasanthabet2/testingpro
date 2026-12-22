import re

from django.core.exceptions import ValidationError

NAME_MIN_LENGTH = 3
NAME_MAX_LENGTH = 100
AGE_MIN = 16
AGE_MAX = 80
PHONE_PREFIXES = ("077", "078", "079")
PHONE_LENGTH = 10
EMAIL_MAX_LENGTH = 100
SEARCH_QUERY_MIN_LENGTH = 1
SEARCH_QUERY_MAX_LENGTH = 100

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_DIGITS_RE = re.compile(r"^\d{10}$")


def validate_member_name(name):
    if not isinstance(name, str):
        raise ValidationError("Name must be text.")
    trimmed = name.strip()
    if len(trimmed) < NAME_MIN_LENGTH or len(trimmed) > NAME_MAX_LENGTH:
        raise ValidationError(
            f"Name must be between {NAME_MIN_LENGTH} and {NAME_MAX_LENGTH} "
            "characters after trimming spaces."
        )
    return trimmed


def validate_member_age(age):
    if isinstance(age, bool) or not isinstance(age, int):
        raise ValidationError("Age must be an integer.")
    if age < AGE_MIN or age > AGE_MAX:
        raise ValidationError(f"Age must be between {AGE_MIN} and {AGE_MAX}.")
    return age



def validate_phone_number(phone):
    if not isinstance(phone, str):
        raise ValidationError("Phone number must be text.")
    if not _PHONE_DIGITS_RE.fullmatch(phone):
        raise ValidationError(f"Phone number must contain exactly {PHONE_LENGTH} digits.")
    if not phone.startswith(PHONE_PREFIXES):
        raise ValidationError(
            "Phone number must start with 077, 078, or 079."
        )
    return phone



def validate_email_format(email):
    if not isinstance(email, str):
        raise ValidationError("Email must be text.")
    if len(email) > EMAIL_MAX_LENGTH:
        raise ValidationError(f"Email must not exceed {EMAIL_MAX_LENGTH} characters.")
    if not _EMAIL_RE.match(email):
        raise ValidationError("Email is not correctly formatted.")
    return email


def validate_search_query(query):
    if not isinstance(query, str):
        raise ValidationError("Search query must be text.")
    trimmed = query.strip()
    if len(trimmed) < SEARCH_QUERY_MIN_LENGTH or len(trimmed) > SEARCH_QUERY_MAX_LENGTH:
        raise ValidationError(
            f"Search query must be between {SEARCH_QUERY_MIN_LENGTH} and "
            f"{SEARCH_QUERY_MAX_LENGTH} characters after trimming spaces."
        )
    return trimmed
