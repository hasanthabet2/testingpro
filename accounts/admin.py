from django.contrib import admin

from .models import FailedLoginAttempt


@admin.register(FailedLoginAttempt)
class FailedLoginAttemptAdmin(admin.ModelAdmin):
    list_display = ("email", "failed_count", "blocked_until")
