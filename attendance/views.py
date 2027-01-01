from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from employees.models import Employee

from .models import Approval, Record


def monday(value):
    try:
        day = date.fromisoformat(value) if value else timezone.localdate()
        return day - timedelta(day.weekday())
    except (ValueError, OverflowError):
        raise Http404


def can_approve(user, employee):
    if employee.user == user:
        return False
    return user.is_hr or bool(employee.manager and employee.manager.user == user)


@login_required
def timesheet(request, employee_pk=None):
    if employee_pk:
        employee = get_object_or_404(Employee, pk=employee_pk)
    else:
        employee = getattr(request.user, "employee", None)
    own = bool(employee and employee.user == request.user)
    if employee and not (own or can_approve(request.user, employee)):
        raise PermissionDenied
    start = monday(request.GET.get("week"))
    records, approval, is_open = [], None, False
    if employee:
        records = list(employee.attendance.filter(
            clock_in__date__gte=start, clock_in__date__lt=start + timedelta(7)))
        approval = Approval.objects.filter(employee=employee, week_start=start).first()
        is_open = employee.attendance.filter(clock_out=None).exists()
    if request.user.is_hr:
        team = Employee.objects.filter(is_active=True)
    else:
        team = Employee.objects.filter(manager__user=request.user, is_active=True)
    return render(request, "timesheet.html", {
        "employee": employee, "own": own, "is_open": is_open, "records": records,
        "total": round(sum(r.hours for r in records), 2), "approval": approval,
        "start": start, "previous": start - timedelta(7), "next": start + timedelta(7),
        "team": team,
        "can_approve": bool(
            employee and not approval and records and can_approve(request.user, employee)
            and start + timedelta(7) <= timezone.localdate()
            and all(r.clock_out for r in records)),
    })


@login_required
@require_POST
@transaction.atomic
def clock(request):
    employee = getattr(request.user, "employee", None)
    if not employee or not employee.is_active:
        raise PermissionDenied
    Employee.objects.select_for_update().get(pk=employee.pk)
    record = employee.attendance.filter(clock_out=None).first()
    if request.POST.get("action") == "in" and not record:
        Record.objects.create(employee=employee)
        messages.success(request, "Clocked in.")
    elif request.POST.get("action") == "out" and record:
        record.clock_out = timezone.now()
        record.save()
        messages.success(request, "Clocked out.")
    return redirect("timesheet")


@login_required
@require_POST
def approve(request, employee_pk, week):
    employee = get_object_or_404(Employee, pk=employee_pk)
    start = monday(week)
    records = employee.attendance.filter(clock_in__date__gte=start, clock_in__date__lt=start + timedelta(7))
    if not can_approve(request.user, employee):
        raise PermissionDenied
    if start + timedelta(7) > timezone.localdate() or not records or records.filter(clock_out=None).exists():
        messages.error(request, "This week cannot be approved yet.")
    else:
        Approval.objects.get_or_create(employee=employee, week_start=start, defaults={"approved_by": request.user})
        messages.success(request, "Timesheet approved.")
    return redirect(f"/attendance/{employee.pk}/?week={start}")
