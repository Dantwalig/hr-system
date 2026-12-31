from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import LeaveForm
from .models import LeaveRequest, LeaveType, days_left


@login_required
def home(request):
    employee = getattr(request.user, "employee", None)
    year = timezone.localdate().year
    balances, mine = [], []
    if employee:
        balances = [(t, days_left(employee, t, year)) for t in LeaveType.objects.all()]
        mine = employee.leave_requests.select_related("leave_type")
    pending = LeaveRequest.objects.filter(status="pending").select_related("employee__user", "employee__manager__user", "leave_type")
    to_decide = [r for r in pending if r.can_be_decided_by(request.user)]
    return render(request, "home.html", {"employee": employee, "balances": balances, "mine": mine, "to_decide": to_decide, "year": year})


@login_required
def request_leave(request):
    employee = getattr(request.user, "employee", None)
    if not employee:
        raise PermissionDenied
    form = LeaveForm(request.POST or None, employee=employee)
    if request.method == "POST" and form.is_valid():
        leave = form.save(commit=False)
        leave.employee = employee
        leave.save()
        messages.success(request, "Leave request sent.")
        return redirect("home")
    return render(request, "form.html", {"form": form, "title": "Request leave"})


@login_required
@require_POST
@transaction.atomic
def decide(request, pk, action):
    leave = get_object_or_404(LeaveRequest.objects.select_for_update(), pk=pk, status="pending")
    if action == "cancel" and leave.employee.user == request.user:
        leave.status = "cancelled"
    elif action in ("approve", "reject") and leave.can_be_decided_by(request.user):
        leave.status = "approved" if action == "approve" else "rejected"
    else:
        raise PermissionDenied
    leave.decided_by, leave.decided_at = request.user, timezone.now()
    leave.save()
    messages.success(request, f"Request {leave.status}.")
    return redirect("home")
