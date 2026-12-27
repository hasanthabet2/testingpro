import pytest
from datetime import timedelta
from django.urls import reverse

from memberships.models import Membership
from memberships.services import create_membership


@pytest.mark.django_db
def test_admin_login_redirects_to_admin_dashboard(client, admin_user):
    response = client.post(
        reverse("accounts:login"),
        {"email": admin_user.email, "password": "Admin@123"},
        follow=True,
    )
    assert response.status_code == 200
    assert response.request["PATH_INFO"] == reverse("members:admin_dashboard")


@pytest.mark.django_db
def test_member_with_temporary_password_redirected_to_change_password(
    client, member_factory
):
    member = member_factory(
        email="firstlogin@example.com",
        password="Member@123",
        must_change_password=True,
    )
    response = client.post(
        reverse("accounts:login"),
        {"email": member.email, "password": "Member@123"},
    )
    assert response.status_code == 302
    assert response.url == reverse("accounts:change_password")


@pytest.mark.django_db
def test_member_role_cannot_open_admin_dashboard(client, member_factory):
    member = member_factory(email="role@example.com", password="Member@123")
    client.force_login(member.user)
    response = client.get(reverse("members:admin_dashboard"))
    assert response.status_code in (302, 403)


@pytest.mark.django_db
def test_admin_role_cannot_open_member_dashboard(client, admin_user):
    client.force_login(admin_user)
    response = client.get(reverse("members:member_dashboard"))
    assert response.status_code in (302, 403)


@pytest.mark.django_db
def test_logout_returns_home(client, admin_user):
    client.force_login(admin_user)
    response = client.get(reverse("accounts:logout"))
    assert response.status_code == 302
    assert response.url == reverse("home")
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_admin_dashboard_statistics_count_entire_directory(
    client, admin_user, member_factory, plans
):
    active_member = member_factory(email="active@example.com")
    expired_member = member_factory(email="expired@example.com")
    from django.utils import timezone

    create_membership(
        active_member,
        plans["monthly"],
        start_date=timezone.localdate(),
    )
    create_membership(
        expired_member,
        plans["monthly"],
        start_date=timezone.localdate() - timedelta(days=60),
    )

    client.force_login(admin_user)
    response = client.get(reverse("members:admin_dashboard"))
    assert response.status_code == 200
    assert response.context["stats"]["total_members"] == 2
    assert response.context["stats"]["active_memberships"] == 1
    assert response.context["stats"]["expired_memberships"] == 1
