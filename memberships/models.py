from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from members.models import Member


class MembershipPlan(models.Model):
    name = models.CharField(max_length=30, unique=True)
    duration_months = models.PositiveSmallIntegerField(unique=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering = ["duration_months"]

    def __str__(self):
        return f"{self.name} - {self.price} JOD"


class Membership(models.Model):
    """One immutable initial or renewal period in a member's history."""

    STATUS_SCHEDULED = "scheduled"
    STATUS_ACTIVE = "active"
    STATUS_EXPIRED = "expired"

    member = models.ForeignKey(
        Member, on_delete=models.CASCADE, related_name="memberships"
    )
    plan = models.ForeignKey(
        MembershipPlan, on_delete=models.PROTECT, related_name="memberships"
    )
    price = models.DecimalField(max_digits=8, decimal_places=2)
    start_date = models.DateField()
    expiration_date = models.DateField()
    is_renewal = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ["-start_date", "-created_at"]
        constraints = [
            models.CheckConstraint(
                check=Q(expiration_date__gt=F("start_date")),
                name="membership_expiration_after_start",
            )
        ]

    @property
    def date_status(self):
        """Return the period's status using its dates rather than a stored flag."""
        today = timezone.localdate()
        if today < self.start_date:
            return self.STATUS_SCHEDULED
        if today < self.expiration_date:
            return self.STATUS_ACTIVE
        return self.STATUS_EXPIRED

    def __str__(self):
        return (
            f"{self.member.member_id} - {self.plan.name} "
            f"({self.start_date} to {self.expiration_date})"
        )
