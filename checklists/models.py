from django.db import models

from employees.models import Employee


class Kind(models.TextChoices):
    ONBOARDING = "onboarding", "Onboarding"
    OFFBOARDING = "offboarding", "Offboarding"


class Owner(models.TextChoices):
    HR = "hr", "HR"
    MANAGER = "manager", "Manager"
    EMPLOYEE = "employee", "Employee"


class TemplateTask(models.Model):
    kind = models.CharField(max_length=20, choices=Kind.choices)
    title = models.CharField(max_length=150)
    owner = models.CharField(max_length=10, choices=Owner.choices)

    class Meta:
        ordering = ["kind", "pk"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"


class Task(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="tasks")
    kind = models.CharField(max_length=20, choices=Kind.choices)
    title = models.CharField(max_length=150)
    owner = models.CharField(max_length=10, choices=Owner.choices)
    done_at = models.DateTimeField(null=True, blank=True)
    done_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ["employee", "kind", "pk"]

    def can_complete(self, user):
        if user.is_hr:
            return True
        person = self.employee
        if self.owner == Owner.MANAGER:
            return bool(person.manager and person.manager.user == user)
        return self.owner == Owner.EMPLOYEE and person.user == user
