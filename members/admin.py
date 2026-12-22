from django.contrib import admin

from .models import Member


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = (
        "member_id",
        "full_name",
        "email",
        "phone_number",
        "age",
        "must_change_password",
        "registration_date",
    )
    search_fields = ("member_id", "full_name", "email", "phone_number")
    list_filter = ("must_change_password",)
