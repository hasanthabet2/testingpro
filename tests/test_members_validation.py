import pytest
from django.core.exceptions import ValidationError

from members.validators import (
    validate_member_age,
    validate_member_name,
    validate_phone_number,
    validate_email_format,
)


@pytest.mark.parametrize(
    ("name", "valid"),
    [
        ("ab", False),
        ("abc", True),
        ("A" * 100, True),
        ("A" * 101, False),
        ("  Ali  ", True),
    ],
)
def test_member_name_ep_and_bva(name, valid):
    if valid:
        assert validate_member_name(name)
    else:
        with pytest.raises(ValidationError):
            validate_member_name(name)


@pytest.mark.parametrize(
    ("age", "valid"),
    [
        (15, False),
        (16, True),
        (80, True),
        (81, False),
        (25.5, False),
        (True, False),
    ],
)
def test_member_age_ep_and_bva(age, valid):
    if valid:
        assert validate_member_age(age) == age
    else:
        with pytest.raises(ValidationError):
            validate_member_age(age)


@pytest.mark.parametrize(
    ("phone", "valid"),
    [
        ("077123456", False),
        ("0771234567", True),
        ("0781234567", True),
        ("0791234567", True),
        ("0761234567", False),
        ("07712345678", False),
        ("077123456X", False),
    ],
)
def test_phone_ep_and_bva(phone, valid):
    if valid:
        assert validate_phone_number(phone) == phone
    else:
        with pytest.raises(ValidationError):
            validate_phone_number(phone)


@pytest.mark.parametrize(
    ("email", "valid"),
    [
        ("member@example.com", True),
        ("bad-email", False),
        ("MEMBER@EXAMPLE.COM", True),
        ("a" * 90 + "@example.com", False),
        ("a" * 88 + "@example.com", True),
    ],
)
def test_email_format(email, valid):
    if valid:
        assert validate_email_format(email)
    else:
        with pytest.raises(ValidationError):
            validate_email_format(email)
