from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.functional import cached_property


class Member(models.Model):
    member_id = models.CharField(max_length=20, unique=True, editable=False)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, unique=True)
    phone_number = models.CharField(max_length=10)
    age = models.PositiveSmallIntegerField()
    must_change_password = models.BooleanField(default=True)
    registration_date = models.DateField(auto_now_add=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="member_profile",
    )

    class Meta:
        ordering = ["-registration_date", "member_id"]
        constraints = [
            models.CheckConstraint(
                check=models.Q(age__gte=16, age__lte=80),
                name="member_age_between_16_and_80",
            ),
            models.CheckConstraint(
                check=models.Q(phone_number__regex=r"^07[789][0-9]{7}$"),
                name="member_phone_is_jordan_mobile",
            ),
        ]

    def __str__(self):
        return f"{self.member_id} - {self.full_name}"

    @cached_property
    def current_membership(self):
        """Return today's active period, or the most recently expired period."""
        today = timezone.localdate()
        memberships = self.memberships.select_related("plan")
        active_membership = memberships.filter(
            start_date__lte=today,
            expiration_date__gt=today,
        ).order_by("-start_date", "-created_at").first()
        if active_membership:
            return active_membership
        return memberships.filter(expiration_date__lte=today).order_by(
            "-expiration_date", "-start_date", "-created_at"
        ).first()

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.lower()
        super().save(*args, **kwargs)
