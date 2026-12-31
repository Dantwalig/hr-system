from django.db import migrations


def add_types(apps, schema_editor):
    LeaveType = apps.get_model("leave", "LeaveType")
    for name, days in [("Annual", 18), ("Sick", 0), ("Unpaid", 0)]:
        LeaveType.objects.get_or_create(name=name, defaults={"days_per_year": days})


class Migration(migrations.Migration):
    dependencies = [("leave", "0001_initial")]
    operations = [migrations.RunPython(add_types, migrations.RunPython.noop)]
