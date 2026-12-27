from datetime import date

import pytest
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from members.models import Member
from members.services import (
    register_member,
    update_member,
    generate_temporary_password,
    search_members,
)


@pytest.mark.django_db
def test_register_member_creates_profile_account_and_membership(plans):
    member, temporary_password = register_member(
        "  Ali Ahmad  ",
        "ALI@EXAMPLE.COM",
        "0771234567",
        25,
        plans["monthly"],
    )

    assert member.full_name == "Ali Ahmad"
    assert member.email == "ali@example.com"
    assert member.member_id.startswith("MEM")
    assert member.user.check_password(temporary_password)
    assert member.memberships.count() == 1
    assert member.memberships.first().plan == plans["monthly"]
    assert member.must_change_password


@pytest.mark.django_db
def test_temporary_password_is_secure_format():
    for _ in range(100):
        password = generate_temporary_password()
        assert len(password) == 8
        assert any(c.isupper() for c in password)
        assert any(c.islower() for c in password)
        assert any(c.isdigit() for c in password)
        assert not any(c.isspace() for c in password)


@pytest.mark.django_db
def test_duplicate_email_is_rejected_for_new_member(plans, member_factory):
    member_factory(email="member@example.com")
    with pytest.raises(ValidationError):
        register_member(
            "Ali Ahmad",
            "MEMBER@EXAMPLE.COM",
            "0771234567",
            25,
            plans["monthly"],
        )


@pytest.mark.django_db
def test_update_member_updates_linked_login_without_changing_memberships(
    member_factory, plans
):
    member = member_factory(email="old@example.com")
    update_member(
        member,
        full_name="Ali Ahmad",
        email="new@example.com",
        phone_number="0781234567",
        age=30,
    )
    member.refresh_from_db()
    member.user.refresh_from_db()
    assert member.full_name == "Ali Ahmad"
    assert member.email == "new@example.com"
    assert member.phone_number == "0781234567"
    assert member.age == 30
    assert member.user.email == "new@example.com"
    assert member.user.username == "new@example.com"
