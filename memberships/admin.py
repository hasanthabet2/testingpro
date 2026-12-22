from django.contrib import admin

from .models import Membership, MembershipPlan


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_months", "price")
    readonly_fields = ("name", "duration_months")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = (
        "member",
        "plan",
        "price",
        "start_date",
        "expiration_date",
        "is_renewal",
        "membership_status",
    )
    list_filter = ("plan", "is_renewal")
    readonly_fields = (
        "member",
        "plan",
        "price",
        "start_date",
        "expiration_date",
        "is_renewal",
        "created_at",
    )

    @admin.display(description="Status")
    def membership_status(self, membership):
        return membership.date_status.title()

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
