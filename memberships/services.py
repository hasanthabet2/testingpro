import calendar
from datetime import date

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Membership, MembershipPlan


def add_calendar_months(start_date, months):
    """Add calendar months and clamp month-end dates when necessary."""
    month_index = start_date.month - 1 + months
    year = start_date.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def calculate_expiration_date(start_date, duration_months):
    """Calculate expiration using a positive number of calendar months."""
    if isinstance(duration_months, bool) or not isinstance(duration_months, int):
        raise ValidationError("Membership duration must be an integer.")
    if duration_months <= 0:
        raise ValidationError("Membership duration must be positive.")
    return add_calendar_months(start_date, duration_months)


def determine_status(expiration_date, today=None):
    """A membership is active before expiration and expired on that date."""
    today = today or timezone.localdate()
    if today < expiration_date:
        return Membership.STATUS_ACTIVE
    return Membership.STATUS_EXPIRED


def calculate_remaining_days(expiration_date, today=None):
    """Return remaining calendar days, never a negative value."""
    today = today or timezone.localdate()
    return max((expiration_date - today).days, 0)


def resolve_plan(plan):
    """Resolve a form/model value or primary key to a stored plan."""
    if isinstance(plan, MembershipPlan):
        return plan
    try:
        return MembershipPlan.objects.get(pk=plan)
    except (MembershipPlan.DoesNotExist, TypeError, ValueError):
        raise ValidationError("The selected membership plan does not exist.")


@transaction.atomic
def create_membership(member, plan, start_date=None):
    """Create the member's initial priced membership period."""
    selected_plan = resolve_plan(plan)
    start_date = start_date or timezone.localdate()
    expiration_date = calculate_expiration_date(
        start_date, selected_plan.duration_months
    )
    _validate_no_overlap(member, start_date, expiration_date)
    return Membership.objects.create(
        member=member,
        plan=selected_plan,
        price=selected_plan.price,
        start_date=start_date,
        expiration_date=expiration_date,
        is_renewal=False,
    )


@transaction.atomic
def renew_membership(current_membership, plan, today=None):
    """Create the next non-overlapping period without changing history."""
    if current_membership is None:
        raise ValidationError("This member does not have a membership to renew.")

    selected_plan = resolve_plan(plan)
    today = today or timezone.localdate()
    member = current_membership.member
    scheduled_periods = Membership.objects.select_for_update().filter(member=member)
    last_period = scheduled_periods.order_by(
        "-expiration_date", "-start_date", "-created_at"
    ).first()

    if last_period and last_period.expiration_date > today:
        start_date = last_period.expiration_date
    else:
        start_date = today

    expiration_date = calculate_expiration_date(
        start_date, selected_plan.duration_months
    )
    _validate_no_overlap(member, start_date, expiration_date)
    return Membership.objects.create(
        member=member,
        plan=selected_plan,
        price=selected_plan.price,
        start_date=start_date,
        expiration_date=expiration_date,
        is_renewal=True,
    )


def _validate_no_overlap(member, start_date, expiration_date):
    """Reject invalid dates and periods that intersect existing history."""
    if expiration_date <= start_date:
        raise ValidationError("Membership expiration must be after its start date.")
    if Membership.objects.filter(
        member=member,
        start_date__lt=expiration_date,
        expiration_date__gt=start_date,
    ).exists():
        raise ValidationError("Membership periods must not overlap.")


def membership_history(member):
    return member.memberships.select_related("plan").all()
