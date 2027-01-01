from django.db.models.signals import post_delete, post_save

from .middleware import current_request
from .models import Entry

TRACKED = [
    "accounts.User", "employees.Employee", "employees.Department",
    "leave.LeaveRequest", "leave.LeaveType", "leave.Holiday", "documents.Document",
    "checklists.Task", "attendance.Record", "attendance.Approval",
]


def record(instance, action):
    request = current_request.get()
    user = getattr(request, "user", None)
    Entry.objects.create(
        actor=user if user and user.is_authenticated else None,
        action=action, model=instance._meta.label, object_id=str(instance.pk),
    )


def saved(sender, instance, created, raw, update_fields, **kwargs):
    if raw or update_fields == frozenset(["last_login"]):
        return
    record(instance, "created" if created else "updated")


def deleted(sender, instance, **kwargs):
    record(instance, "deleted")


def connect():
    for label in TRACKED:
        post_save.connect(saved, sender=label, dispatch_uid=f"audit_save_{label}")
        post_delete.connect(deleted, sender=label, dispatch_uid=f"audit_delete_{label}")
