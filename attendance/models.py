from django.db import models
from django.utils import timezone

from employees.models import Employee


class Record(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="attendance")
    clock_in = models.DateTimeField(default=timezone.now)
    clock_out = models.DateTimeField(null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["clock_in"]
        constraints = [models.UniqueConstraint(
            fields=["employee"], condition=models.Q(clock_out=None), name="one_open_record")]

    @property
    def hours(self):
        if not self.clock_out:
            return 0
        return round((self.clock_out - self.clock_in).total_seconds() / 3600, 2)


class Approval(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    week_start = models.DateField()
    approved_by = models.ForeignKey("accounts.User", null=True, on_delete=models.SET_NULL)
    approved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["employee", "week_start"], name="one_approval_per_week")]
