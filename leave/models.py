from datetime import timedelta

from django.db import models

from employees.models import Employee


def working_days(start, end):
    """Weekdays from start to end, inclusive, without public holidays."""
    off = set(Holiday.objects.filter(date__range=(start, end)).values_list("date", flat=True))
    days = (start + timedelta(n) for n in range((end - start).days + 1))
    return sum(d.weekday() < 5 and d not in off for d in days)


class LeaveType(models.Model):
    name = models.CharField(max_length=50, unique=True)
    days_per_year = models.PositiveIntegerField(default=0, help_text="0 means no limit")

    def __str__(self):
        return self.name


class LeaveRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="leave_requests")
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    decided_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL)
    decided_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def days(self):
        return working_days(self.start_date, self.end_date)

    def can_be_decided_by(self, user):
        if self.employee.user == user:
            return False
        manager = self.employee.manager
        return user.is_hr or bool(manager and manager.user == user)


def days_left(employee, leave_type, year):
    if not leave_type.days_per_year:
        return None
    taken = LeaveRequest.objects.filter(
        employee=employee, leave_type=leave_type, start_date__year=year,
        status__in=["pending", "approved"],
    )
    return leave_type.days_per_year - sum(r.days for r in taken)


class Holiday(models.Model):
    date = models.DateField(unique=True)
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ["date"]

    def __str__(self):
        return f"{self.name} ({self.date})"
