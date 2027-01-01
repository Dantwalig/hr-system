from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from employees.models import Employee

from .models import Kind, Task, TemplateTask


@login_required
def task_list(request):
    open_tasks = Task.objects.filter(done_at=None).select_related("employee__user", "employee__manager__user")
    tasks = [t for t in open_tasks if t.can_complete(request.user)]
    return render(request, "tasks.html", {"tasks": tasks})


@login_required
@require_POST
def complete(request, pk):
    task = get_object_or_404(Task, pk=pk, done_at=None)
    if not task.can_complete(request.user):
        raise PermissionDenied
    task.done_at, task.done_by = timezone.now(), request.user
    task.save()
    messages.success(request, "Task completed.")
    return redirect("tasks")


@login_required
@require_POST
def start(request, employee_pk, kind):
    if not request.user.is_hr:
        raise PermissionDenied
    if kind not in Kind.values:
        raise Http404
    employee = get_object_or_404(Employee, pk=employee_pk)
    if employee.tasks.filter(kind=kind, done_at=None).exists():
        messages.error(request, "This checklist is already in progress.")
    else:
        Task.objects.bulk_create(
            Task(employee=employee, kind=kind, title=t.title, owner=t.owner)
            for t in TemplateTask.objects.filter(kind=kind)
        )
        messages.success(request, "Checklist started.")
    return redirect("profile", employee.pk)
