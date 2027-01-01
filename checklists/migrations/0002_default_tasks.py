from django.db import migrations

TASKS = [
    ("onboarding", "Create work email and system access", "hr"),
    ("onboarding", "Collect signed contract", "hr"),
    ("onboarding", "Introduce to the team", "manager"),
    ("onboarding", "Read company policies", "employee"),
    ("offboarding", "Hand over current work", "employee"),
    ("offboarding", "Collect company equipment", "manager"),
    ("offboarding", "Hold exit interview", "hr"),
    ("offboarding", "Remove system access", "hr"),
]


def seed(apps, schema_editor):
    model = apps.get_model("checklists", "TemplateTask")
    for kind, title, owner in TASKS:
        model.objects.get_or_create(kind=kind, title=title, defaults={"owner": owner})


class Migration(migrations.Migration):
    dependencies = [("checklists", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
