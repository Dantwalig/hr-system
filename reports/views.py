import csv

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from audit.models import Entry
from employees.models import Employee
from leave.models import LeaveRequest


def require_hr(user):
    if not user.is_hr:
        raise PermissionDenied


def safe(value):
    """Stop spreadsheet apps from running a cell as a formula."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def csv_response(name, header, rows):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{name}.csv"'
    writer = csv.writer(response)
    writer.writerow(header)
    writer.writerows([safe(v) for v in row] for row in rows)
    return response


def approved_leave(year):
    return LeaveRequest.objects.filter(status="approved", start_date__year=year).select_related("employee__user", "leave_type")


@login_required
def overview(request):
    require_hr(request.user)
    year = timezone.localdate().year
    active = Employee.objects.filter(is_active=True)
    leave = {}
    for item in approved_leave(year):
        leave[item.leave_type.name] = leave.get(item.leave_type.name, 0) + item.days
    return render(request, "reports.html", {
        "year": year, "total": active.count(), "leave": leave.items(),
        "departments": active.values("department__name").annotate(n=Count("id")).order_by("department__name"),
        "entries": Entry.objects.select_related("actor")[:50],
    })


@login_required
def employees_csv(request):
    require_hr(request.user)
    people = Employee.objects.select_related("user", "department")
    return csv_response(
        "employees", ["Number", "Name", "Email", "Title", "Department", "Start date", "Active"],
        ([p.employee_number, p, p.user.email, p.job_title, p.department, p.start_date, p.is_active] for p in people))


@login_required
def leave_csv(request):
    require_hr(request.user)
    return csv_response(
        "leave", ["Employee", "Type", "Start", "End", "Days"],
        ([r.employee, r.leave_type, r.start_date, r.end_date, r.days]
         for r in approved_leave(timezone.localdate().year)))
