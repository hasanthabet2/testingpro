from datetime import date

import pytest
from django.contrib.auth import get_user_model

from members.models import Member
from memberships.models import Membership, MembershipPlan


@pytest.fixture
def plans(db):
    definitions = {
        "monthly": ("Monthly", 1, "20.00"),
        "quarterly": ("Quarterly", 3, "55.00"),
        "semiannual": ("Semi-Annual", 6, "100.00"),
        "annual": ("Annual", 12, "180.00"),
    }
    result = {}
    for key, (name, duration, price) in definitions.items():
        plan, _ = MembershipPlan.objects.update_or_create(
            duration_months=duration,
            defaults={"name": name, "price": price},
        )
        result[key] = plan
    return result


@pytest.fixture
def admin_user(db):
    return get_user_model().objects.create_user(
        username="admin@example.com",
        email="admin@example.com",
        password="Admin@123",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def member_factory(db):
    def factory(
        *,
        full_name="Test Member",
        email="member@example.com",
        phone_number="0771234567",
        age=25,
        password="Member@123",
        must_change_password=False,
    ):
        user = get_user_model().objects.create_user(
            username=email,
            email=email,
            password=password,
        )
        return Member.objects.create(
            member_id=f"MEM{Member.objects.count():04d}",
            full_name=full_name,
            email=email,
            phone_number=phone_number,
            age=age,
            user=user,
            must_change_password=must_change_password,
        )

    return factory
