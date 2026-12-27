from datetime import date

import pytest
from django.core.exceptions import ValidationError

from memberships.models import Membership
from memberships.services import (
    add_calendar_months,
    calculate_expiration_date,
    calculate_remaining_days,
    create_membership,
    determine_status,
    renew_membership,
)


@pytest.mark.parametrize(
    ("start", "months", "expected"),
    [
        (date(2024, 1, 31), 1, date(2024, 2, 29)),
        (date(2023, 1, 31), 1, date(2023, 2, 28)),
        (date(2024, 4, 30), 1, date(2024, 5, 30)),
        (date(2024, 12, 15), 1, date(2025, 1, 15)),
    ],
)
def test_calendar_month_expiration(start, months, expected):
    assert add_calendar_months(start, months) == expected


@pytest.mark.parametrize(
    ("duration", "valid"),
    [
        (1, True),
        (12, True),
        (0, False),
        (-1, False),
        (True, False),
        (1.5, False),
    ],
)
def test_expiration_duration_validation(duration, valid):
    if valid:
        assert calculate_expiration_date(date(2026, 1, 15), duration)
    else:
        with pytest.raises(ValidationError):
            calculate_expiration_date(date(2026, 1, 15), duration)


@pytest.mark.parametrize(
    ("today", "expiration", "status"),
    [
        (date(2026, 1, 14), date(2026, 1, 15), Membership.STATUS_ACTIVE),
        (date(2026, 1, 15), date(2026, 1, 15), Membership.STATUS_EXPIRED),
        (date(2026, 1, 16), date(2026, 1, 15), Membership.STATUS_EXPIRED),
    ],
)
def test_membership_status_boundary(today, expiration, status):
    assert determine_status(expiration, today=today) == status


@pytest.mark.parametrize(
    ("today", "expiration", "remaining"),
    [
        (date(2026, 1, 1), date(2026, 1, 5), 4),
        (date(2026, 1, 2), date(2026, 1, 5), 3),
        (date(2026, 1, 4), date(2026, 1, 5), 1),
        (date(2026, 1, 5), date(2026, 1, 5), 0),
        (date(2026, 1, 6), date(2026, 1, 5), 0),
    ],
)
def test_remaining_days_boundary(today, expiration, remaining):
    assert calculate_remaining_days(expiration, today=today) == remaining


@pytest.mark.django_db
def test_create_initial_membership_uses_current_plan_price(member_factory, plans):
    member = member_factory()
    membership = create_membership(
        member, plans["monthly"], start_date=date(2026, 1, 1)
    )

    assert membership.start_date == date(2026, 1, 1)
    assert membership.expiration_date == date(2026, 2, 1)
    assert membership.price == plans["monthly"].price


@pytest.mark.django_db
def test_renew_active_membership_starts_at_previous_expiration(
    member_factory, plans
):
    member = member_factory()
    initial = create_membership(
        member, plans["monthly"], start_date=date(2026, 1, 1)
    )
    renewal = renew_membership(
        initial, plans["annual"], today=date(2026, 1, 15)
    )

    assert renewal.start_date == date(2026, 2, 1)
    assert renewal.expiration_date == date(2027, 2, 1)
    assert renewal.price == plans["annual"].price
    assert not initial.is_renewal
    assert renewal.is_renewal


@pytest.mark.django_db
def test_renew_expired_membership_starts_today(member_factory, plans):
    member = member_factory()
    initial = create_membership(
        member, plans["monthly"], start_date=date(2025, 1, 1)
    )
    renewal = renew_membership(
        initial, plans["quarterly"], today=date(2026, 1, 1)
    )

    assert renewal.start_date == date(2026, 1, 1)
    assert renewal.expiration_date == date(2026, 4, 1)


@pytest.mark.django_db
def test_multiple_renewals_do_not_overlap(member_factory, plans):
    member = member_factory()
    initial = create_membership(
        member, plans["monthly"], start_date=date(2026, 1, 1)
    )
    first = renew_membership(initial, plans["quarterly"], today=date(2026, 1, 15))
    second = renew_membership(first, plans["annual"], today=date(2026, 1, 15))

    assert first.start_date == date(2026, 2, 1)
    assert first.expiration_date == date(2026, 5, 1)
    assert second.start_date == first.expiration_date
    assert second.expiration_date == date(2027, 5, 1)

    periods = member.memberships.all()
    assert periods.count() == 3
    for period in periods:
        assert not Membership.objects.filter(
            member=member,
            start_date__lt=period.expiration_date,
            expiration_date__gt=period.start_date,
        ).exclude(pk=period.pk).exists()
