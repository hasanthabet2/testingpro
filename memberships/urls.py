from django.urls import path

from . import views

app_name = "memberships"

urlpatterns = [
    path(
        "renew/<str:member_id>/",
        views.admin_renew_membership_view,
        name="admin_renew_membership",
    ),
    path(
        "history/<str:member_id>/",
        views.admin_member_history_view,
        name="admin_member_history",
    ),
    path("my-history/", views.member_history_view, name="member_history"),
]
