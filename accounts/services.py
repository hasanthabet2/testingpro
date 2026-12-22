from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import FailedLoginAttempt
from .validators import validate_password_length


def is_locked_out(email, now=None):
    now = now or timezone.now()
    try:
        attempt = FailedLoginAttempt.objects.get(email__iexact=email)
    except FailedLoginAttempt.DoesNotExist:
        return False
    if attempt.blocked_until and attempt.blocked_until > now:
        return True
    if attempt.blocked_until and attempt.blocked_until <= now:
        attempt.failed_count = 0
        attempt.blocked_until = None
        attempt.save(update_fields=["failed_count", "blocked_until"])
    return False


def register_failed_login(email, now=None):
    now = now or timezone.now()
    max_attempts = getattr(settings, "MAX_FAILED_LOGIN_ATTEMPTS", 5)
    block_minutes = getattr(settings, "LOGIN_BLOCK_MINUTES", 15)

    attempt, _ = FailedLoginAttempt.objects.get_or_create(email=email.lower())
    attempt.failed_count += 1
    attempt.last_failed_at = now
    if attempt.failed_count >= max_attempts:
        attempt.blocked_until = now + timedelta(minutes=block_minutes)
    attempt.save()
    return attempt


def reset_failed_login(email):
    FailedLoginAttempt.objects.filter(email__iexact=email).update(
        failed_count=0, blocked_until=None
    )


def authenticate_login(email, password, now=None):
    """Authenticate by email while enforcing the configured login lockout."""
    now = now or timezone.now()
    if is_locked_out(email, now):
        raise ValidationError(
            "Too many failed login attempts. Please try again later."
        )

    from django.contrib.auth import get_user_model

    user_model = get_user_model()
    account = user_model.objects.filter(email__iexact=email).first()
    user = None
    if account is not None:
        user = authenticate(username=account.get_username(), password=password)
    if user is None or not user.is_active:
        register_failed_login(email, now)
        raise ValidationError("Invalid email or password.")

    reset_failed_login(email)
    return user


@transaction.atomic
def change_member_password(member, current_password, new_password):
    """Change a member password and clear the first-login requirement."""
    if not member.user.check_password(current_password):
        raise ValidationError("The current password is incorrect.")
    validate_password_length(new_password)
    if current_password == new_password:
        raise ValidationError("The new password must be different from the current password.")
    member.user.set_password(new_password)
    member.user.save(update_fields=["password"])
    member.must_change_password = False
    member.save(update_fields=["must_change_password"])
    return member



@transaction.atomic
def reset_member_password(member):
    from members.services import generate_temporary_password

    temporary_password = generate_temporary_password()

    while member.user.check_password(temporary_password):
        temporary_password = generate_temporary_password()

    member.user.set_password(temporary_password)
    member.user.save(update_fields=["password"])
    member.must_change_password = True
    member.save(update_fields=["must_change_password"])
    return temporary_password
