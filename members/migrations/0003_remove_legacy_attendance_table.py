from django.db import migrations


def remove_attendance_table(apps, schema_editor):
    table_name = "attendance_attendance"
    if table_name in schema_editor.connection.introspection.table_names():
        schema_editor.execute(f'DROP TABLE "{table_name}"')
    ContentType = apps.get_model("contenttypes", "ContentType")
    ContentType.objects.filter(app_label="attendance").delete()
    ContentType.objects.filter(app_label="accounts", model="otp").delete()
    ContentType.objects.filter(
        app_label="memberships", model="membershiphistory"
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("contenttypes", "0002_remove_content_type_name"),
        ("members", "0002_immediate_member_accounts"),
    ]

    operations = [
        migrations.RunPython(remove_attendance_table, migrations.RunPython.noop)
    ]
