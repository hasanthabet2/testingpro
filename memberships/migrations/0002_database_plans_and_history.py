from decimal import Decimal

import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models
from django.db.models import Q


PLAN_DATA = (
    ("Monthly", 1, Decimal("20.00")),
    ("Quarterly", 3, Decimal("55.00")),
    ("Semi-Annual", 6, Decimal("100.00")),
    ("Annual", 12, Decimal("180.00")),
)


def migrate_plans_and_history(apps, schema_editor):
    MembershipPlan = apps.get_model("memberships", "MembershipPlan")
    Membership = apps.get_model("memberships", "Membership")
    MembershipHistory = apps.get_model("memberships", "MembershipHistory")

    plans = {}
    for name, months, price in PLAN_DATA:
        plan, _ = MembershipPlan.objects.get_or_create(
            duration_months=months,
            defaults={"name": name, "price": price},
        )
        plans[months] = plan

    for current in Membership.objects.all():
        current.plan = plans[current.plan_months]
        current.price = current.plan.price
        current.is_current = True

        matching_history = (
            MembershipHistory.objects.filter(
                member_id=current.member_id,
                plan_months=current.plan_months,
                start_date=current.start_date,
                expiration_date=current.expiration_date,
            )
            .order_by("-recorded_at")
            .first()
        )
        if matching_history:
            current.is_renewal = matching_history.is_renewal
            current.created_at = matching_history.recorded_at
        current.save()

        history_rows = MembershipHistory.objects.filter(member_id=current.member_id)
        for history in history_rows:
            if matching_history and history.pk == matching_history.pk:
                continue
            plan = plans[history.plan_months]
            Membership.objects.create(
                member_id=history.member_id,
                plan=plan,
                price=plan.price,
                start_date=history.start_date,
                expiration_date=history.expiration_date,
                is_renewal=history.is_renewal,
                is_current=False,
                created_at=history.recorded_at,
            )


class Migration(migrations.Migration):
    dependencies = [
        ("members", "0002_immediate_member_accounts"),
        ("memberships", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="MembershipPlan",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=30, unique=True)),
                ("duration_months", models.PositiveSmallIntegerField(unique=True)),
                ("price", models.DecimalField(decimal_places=2, max_digits=8)),
            ],
            options={"ordering": ["duration_months"]},
        ),
        migrations.AddField(
            model_name="membership",
            name="created_at",
            field=models.DateTimeField(default=django.utils.timezone.now, editable=False),
        ),
        migrations.AddField(
            model_name="membership",
            name="is_current",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="membership",
            name="is_renewal",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="membership",
            name="plan",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="memberships",
                to="memberships.membershipplan",
            ),
        ),
        migrations.AddField(
            model_name="membership",
            name="price",
            field=models.DecimalField(decimal_places=2, max_digits=8, null=True),
        ),
        migrations.AlterField(
            model_name="membership",
            name="member",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="memberships",
                to="members.member",
            ),
        ),
        migrations.RunPython(migrate_plans_and_history, migrations.RunPython.noop),
        migrations.RemoveField(model_name="membership", name="expiration_reminder_sent"),
        migrations.RemoveField(model_name="membership", name="plan_months"),
        migrations.DeleteModel(name="MembershipHistory"),
        migrations.AlterField(
            model_name="membership",
            name="plan",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="memberships",
                to="memberships.membershipplan",
            ),
        ),
        migrations.AlterField(
            model_name="membership",
            name="price",
            field=models.DecimalField(decimal_places=2, max_digits=8),
        ),
        migrations.AlterModelOptions(
            name="membership",
            options={"ordering": ["-start_date", "-created_at"]},
        ),
        migrations.AddConstraint(
            model_name="membership",
            constraint=models.UniqueConstraint(
                condition=Q(is_current=True),
                fields=("member",),
                name="one_current_membership_per_member",
            ),
        ),
    ]
