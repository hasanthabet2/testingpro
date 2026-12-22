import secrets
import string
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import IntegerField, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce
from django.utils import timezone

from . import validators
from .models import Member
from memberships.models import Membership

TEMPORARY_PASSWORD_LENGTH = 8
TEMPORARY_PASSWORD_ALPHABET = (
    string.ascii_letters + string.digits + string.punctuation
)

def generate_member_id():
    last = Member.objects.order_by("-id").first()
    next_number = (last.id + 1) if last else 1
    candidate = f"MEM{next_number:04d}"
    while Member.objects.filter(member_id=candidate).exists():
        next_number += 1
        candidate = f"MEM{next_number:04d}"
    return candidate



def generate_temporary_password():
    while True:
        password = "".join(
            secrets.choice(TEMPORARY_PASSWORD_ALPHABET)
            for _ in range(TEMPORARY_PASSWORD_LENGTH)
        )
        if (
            any(character.islower() for character in password)
            and any(character.isupper() for character in password)
            and any(character.isdigit() for character in password)
            and any(character in string.punctuation for character in password)
        ):
            return password



def _validate_member_data(full_name, email, phone_number, age, current_member=None):
    errors = {}
    cleaned = {}
    fields = (
        ("full_name", full_name, validators.validate_member_name),
        ("email", email, validators.validate_email_format),
        ("phone_number", phone_number, validators.validate_phone_number),
        ("age", age, validators.validate_member_age),
    )
    for field_name, value, validator in fields:
        try:
            cleaned[field_name] = validator(value)
        except ValidationError as exc:
            errors[field_name] = exc.messages

    if not errors:
        user_model = get_user_model()
        member_matches = Member.objects.filter(email__iexact=cleaned["email"])
        account_matches = user_model.objects.filter(
            Q(email__iexact=cleaned["email"])
            | Q(username__iexact=cleaned["email"])
        )
        if current_member is not None:
            member_matches = member_matches.exclude(pk=current_member.pk)
            account_matches = account_matches.exclude(pk=current_member.user_id)
        if member_matches.exists() or account_matches.exists():
            errors["email"] = ["An account with this email address already exists."]

    if errors:
        raise ValidationError(errors)
    return (
        cleaned["full_name"],
        cleaned["email"],
        cleaned["phone_number"],
        cleaned["age"],
    )


@transaction.atomic
def register_member(full_name, email, phone_number, age, plan):
    """Create a member and return the one-time plaintext temporary password."""
    full_name, email, phone_number, age = _validate_member_data(
        full_name, email, phone_number, age
    )

    from memberships.services import create_membership, resolve_plan

    selected_plan = resolve_plan(plan)
    temporary_password = generate_temporary_password()
    user_model = get_user_model()
    normalized_email = email.lower()
    user = user_model(username=normalized_email, email=normalized_email)
    user.set_password(temporary_password)
    user.save()

    member = Member.objects.create(
        member_id=generate_member_id(),
        full_name=full_name,
        email=normalized_email,
        phone_number=phone_number,
        age=age,
        user=user,
        must_change_password=True,
    )
    create_membership(member, selected_plan)
    return member, temporary_password


@transaction.atomic
def update_member(member, full_name=None, email=None, phone_number=None, age=None):
    new_full_name, new_email, new_phone, new_age = _validate_member_data(
        full_name if full_name is not None else member.full_name,
        email if email is not None else member.email,
        phone_number if phone_number is not None else member.phone_number,
        age if age is not None else member.age,
        current_member=member,
    )

    member.full_name = new_full_name
    member.email = new_email
    member.phone_number = new_phone
    member.age = new_age
    member.save()
    if member.user.email.lower() != new_email.lower():
        member.user.email = new_email.lower()
        member.user.username = new_email.lower()
        member.user.save(update_fields=["email", "username"])
    return member


def search_members(query, queryset=None):
    query = validators.validate_search_query(query)
    qs = queryset if queryset is not None else Member.objects.all()
    return qs.filter(
        Q(full_name__icontains=query)
        | Q(member_id__icontains=query)
        | Q(phone_number__icontains=query)
    )



def filter_members(queryset=None, plan_duration=None, membership_status=None):
    qs = queryset if queryset is not None else Member.objects.all()
    today = timezone.localdate()
    qs = _with_effective_membership(qs, today)
    if plan_duration is not None:
        qs = qs.filter(_display_plan_duration=plan_duration)
    if membership_status is not None:
        if membership_status == "active":
            qs = qs.filter(_active_membership_id__isnull=False)
        elif membership_status == "expired":
            qs = qs.filter(
                _active_membership_id__isnull=True,
                _expired_membership_id__isnull=False,
            )
    return qs



def _with_effective_membership(queryset, today):
    """Annotate members with the period that should be displayed today."""

    active_periods = Membership.objects.filter(
        member_id=OuterRef("pk"),
        start_date__lte=today,
        expiration_date__gt=today,
    ).order_by("-start_date", "-created_at")
    expired_periods = Membership.objects.filter(
        member_id=OuterRef("pk"),
        expiration_date__lte=today,
    ).order_by("-expiration_date", "-start_date", "-created_at")

    return queryset.annotate(
        _active_membership_id=Subquery(active_periods.values("pk")[:1]),
        _expired_membership_id=Subquery(expired_periods.values("pk")[:1]),
        _active_expiration_date=Subquery(
            active_periods.values("expiration_date")[:1]
        ),
        _display_plan_duration=Coalesce(
            Subquery(active_periods.values("plan__duration_months")[:1]),
            Subquery(expired_periods.values("plan__duration_months")[:1]),
            output_field=IntegerField(),
        ),
    )


def dashboard_statistics():
    total_members = Member.objects.count()
    active_count = filter_members(membership_status="active").count()
    expired_count = filter_members(membership_status="expired").count()
    return {
        "total_members": total_members,
        "active_memberships": active_count,
        "expired_memberships": expired_count,
    }


def expiring_soon_members(today=None):
    today = today or timezone.localdate()
    return (
        _with_effective_membership(Member.objects.all(), today)
        .filter(
            _active_expiration_date__gte=today + timedelta(days=1),
            _active_expiration_date__lte=today + timedelta(days=3),
        )
        .order_by("_active_expiration_date", "full_name")
    )
