import django.db.models.deletion
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import migrations, models


def link_legacy_members_to_accounts(apps, schema_editor):
    Member = apps.get_model("members", "Member")
    User = apps.get_model("auth", "User")

    for member in Member.objects.all():
        was_active = member.account_status == "active"
        if member.user_id is None:
            username = member.email.lower()
            if User.objects.filter(username__iexact=username).exists():
                username = f"legacy-member-{member.pk}"
            user = User(username=username, email=member.email.lower(), is_active=True)
            user.password = make_password(None)
            user.save()
            member.user_id = user.pk
        member.must_change_password = not was_active
        member.save(update_fields=["user", "must_change_password"])


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("members", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="member",
            name="must_change_password",
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(link_legacy_members_to_accounts, migrations.RunPython.noop),
        migrations.RemoveField(model_name="member", name="account_status"),
        migrations.AlterField(
            model_name="member",
            name="email",
            field=models.EmailField(max_length=100, unique=True),
        ),
        migrations.AlterField(
            model_name="member",
            name="must_change_password",
            field=models.BooleanField(default=True),
        ),
        migrations.AlterField(
            model_name="member",
            name="user",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="member_profile",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddConstraint(
            model_name="member",
            constraint=models.CheckConstraint(
                check=models.Q(age__gte=16, age__lte=80),
                name="member_age_between_16_and_80",
            ),
        ),
        migrations.AddConstraint(
            model_name="member",
            constraint=models.CheckConstraint(
                check=models.Q(phone_number__regex=r"^07[789][0-9]{7}$"),
                name="member_phone_is_jordan_mobile",
            ),
        ),
    ]
