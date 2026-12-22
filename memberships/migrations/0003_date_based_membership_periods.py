from django.db import migrations, models
from django.db.models import F, Q


class Migration(migrations.Migration):
    dependencies = [
        ("memberships", "0002_database_plans_and_history"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="membership",
            name="one_current_membership_per_member",
        ),
        migrations.RemoveField(
            model_name="membership",
            name="is_current",
        ),
        migrations.AddConstraint(
            model_name="membership",
            constraint=models.CheckConstraint(
                check=Q(expiration_date__gt=F("start_date")),
                name="membership_expiration_after_start",
            ),
        ),
    ]
