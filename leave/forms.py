from django import forms

from .models import LeaveRequest, days_left, working_days


class LeaveForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ["leave_type", "start_date", "end_date", "reason"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, employee, **kwargs):
        super().__init__(*args, **kwargs)
        self.employee = employee

    def clean(self):
        data = super().clean()
        start, end, kind = data.get("start_date"), data.get("end_date"), data.get("leave_type")
        if not (start and end and kind):
            return data
        if end < start:
            raise forms.ValidationError("The end date is before the start date.")
        if start.year != end.year:
            raise forms.ValidationError("Send a separate request for each year.")
        days = working_days(start, end)
        if not days:
            raise forms.ValidationError("These dates have no working days.")
        if self.employee.leave_requests.filter(
            status__in=["pending", "approved"], start_date__lte=end, end_date__gte=start
        ).exists():
            raise forms.ValidationError("You already have leave on some of these dates.")
        left = days_left(self.employee, kind, start.year)
        if left is not None and days > left:
            raise forms.ValidationError(f"You asked for {days} days but have {left} left.")
        return data
