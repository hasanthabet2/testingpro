from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from accounts.models import FailedLoginAttempt
from accounts.services import (
    authenticate_login,
    change_member_password,
    is_locked_out,
    register_failed_login,
    reset_member_password,
)
from accounts.validators import validate_password_length


@pytest.mark.parametrize(
    ("password", "valid"),
    [
        ("Abc@123", False),
        ("Abcd@123", True),
        ("Abcdefghijklmn@1", True),
        ("Abcdefghijklmnop@1", False),
        ("abcdefgh@1", False),
        ("ABCDEFGH@1", False),
        ("Abcdefghi", False),
        ("Abcd ef@1", False),
    ],
)
def test_password_validation_boundaries(password, valid):
    if valid:
        assert validate_password_length(password) == password
    else:
        with pytest.raises(ValidationError):
            validate_password_length(password)


@pytest.mark.django_db
def test_login_lockout_on_fifth_failure(member_factory):
    member = member_factory(password="Member@123")
    now = timezone.now()

    for _ in range(4):
        with pytest.raises(ValidationError):
            authenticate_login(member.email, "Wrong@123", now=now)

    attempt = FailedLoginAttempt.objects.get(email=member.email)
    assert attempt.failed_count == 4
    assert attempt.blocked_until is None

    with pytest.raises(ValidationError):
        authenticate_login(member.email, "Wrong@123", now=now)

    assert is_locked_out(member.email, now=now)
    attempt.refresh_from_db()
    assert attempt.failed_count == 5
    assert attempt.blocked_until == now + timedelta(minutes=15)


@pytest.mark.django_db
def test_login_lockout_expires_after_fifteen_minutes(member_factory):
    member = member_factory(password="Member@123")
    now = timezone.now()

    for _ in range(5):
        register_failed_login(member.email, now=now)

    assert is_locked_out(member.email, now=now + timedelta(minutes=14))
    assert not is_locked_out(member.email, now=now + timedelta(minutes=15))


@pytest.mark.django_db
def test_successful_login_resets_failed_attempts(member_factory):
    member = member_factory(password="Member@123")
    now = timezone.now()

    for _ in range(3):
        with pytest.raises(ValidationError):
            authenticate_login(member.email, "Wrong@123", now=now)

    user = authenticate_login(member.email, "Member@123", now=now)
    attempt = FailedLoginAttempt.objects.get(email=member.email)
    assert user.pk == member.user.pk
    assert attempt.failed_count == 0
    assert attempt.blocked_until is None


@pytest.mark.django_db
def test_change_password_rules_and_hash(member_factory):
    member = member_factory(password="OldPass@1")

    with pytest.raises(ValidationError):
        change_member_password(member, "OldPass@1", "OldPass@1")
    assert member.user.check_password("OldPass@1")

    change_member_password(member, "OldPass@1", "NewPass@2")
    member.refresh_from_db()
    member.user.refresh_from_db()
    assert member.user.check_password("NewPass@2")
    assert not member.user.check_password("OldPass@1")
    assert not member.must_change_password


@pytest.mark.django_db
def test_password_reset_returns_temporary_password(member_factory):
    member = member_factory(password="OldPass@1")
    temporary_password = reset_member_password(member)

    member.refresh_from_db()
    member.user.refresh_from_db()
    assert len(temporary_password) == 8
    assert any(c.isupper() for c in temporary_password)
    assert any(c.islower() for c in temporary_password)
    assert any(c.isdigit() for c in temporary_password)
    assert not any(c.isspace() for c in temporary_password)
    assert member.user.check_password(temporary_password)
    assert not member.user.check_password("OldPass@1")
    assert member.must_change_password
