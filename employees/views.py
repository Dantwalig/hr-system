from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EmployeeForm
from .models import Employee


@login_required
def directory(request):
    query = request.GET.get("q", "").strip()
    people = Employee.objects.select_related("user", "department").filter(is_active=True)
    if query:
        people = people.filter(
            Q(user__first_name__icontains=query) | Q(user__last_name__icontains=query)
            | Q(job_title__icontains=query) | Q(department__name__icontains=query)
        )
    if request.user.is_hr and not query:
        people = Employee.objects.select_related("user", "department")
    return render(request, "directory.html", {"people": people, "query": query})


@login_required
def profile(request, pk):
    person = get_object_or_404(Employee, pk=pk)
    private = (
        request.user.is_hr
        or person.user == request.user
        or (person.manager and person.manager.user == request.user)
    )
    return render(request, "profile.html", {"person": person, "private": private})


@login_required
def edit(request, pk=None):
    if not request.user.is_hr:
        raise PermissionDenied
    person = get_object_or_404(Employee, pk=pk) if pk else None
    form = EmployeeForm(request.POST or None, instance=person)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, "Employee saved.")
        return redirect("profile", saved.pk)
    return render(request, "form.html", {"form": form, "title": "Edit employee" if pk else "Add employee"})
