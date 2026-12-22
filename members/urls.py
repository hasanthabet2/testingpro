from django.urls import path

from . import views

app_name = "members"

urlpatterns = [
    path("dashboard/", views.admin_dashboard_view, name="admin_dashboard"),
    path("register/", views.admin_register_member_view, name="admin_register_member"),
    path("details/<str:member_id>/", views.admin_member_detail_view, name="admin_member_detail"),
    path("edit/<str:member_id>/", views.admin_edit_member_view, name="admin_edit_member"),
    path(
        "reset-password/<str:member_id>/",
        views.admin_reset_password_view,
        name="admin_reset_password",
    ),
    path("list/", views.admin_member_list_view, name="admin_member_list"),
    path("my-dashboard/", views.member_dashboard_view, name="member_dashboard"),
]
