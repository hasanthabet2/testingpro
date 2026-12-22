from django.db import models


class FailedLoginAttempt(models.Model):

    email = models.EmailField(unique=True)
    failed_count = models.PositiveSmallIntegerField(default=0)
    last_failed_at = models.DateTimeField(null=True, blank=True)
    blocked_until = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.email} ({self.failed_count} failed)"
