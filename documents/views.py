from pathlib import Path

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from employees.models import Employee

from .models import Document


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "file"]


def can_view(user, employee):
    return user.is_hr or employee.user == user


@login_required
def index(request, employee_pk):
    employee = get_object_or_404(Employee, pk=employee_pk)
    if not can_view(request.user, employee):
        raise PermissionDenied
    form = DocumentForm(request.POST or None, request.FILES or None, instance=Document(employee=employee))
    if request.method == "POST":
        if not request.user.is_hr:
            raise PermissionDenied
        if form.is_valid():
            form.save()
            messages.success(request, "Document uploaded.")
            return redirect("documents", employee.pk)
    return render(request, "documents.html", {"person": employee, "form": form})


@login_required
def download(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if not can_view(request.user, document.employee):
        raise PermissionDenied
    name = document.title + Path(document.file.name).suffix
    return FileResponse(document.file.open("rb"), as_attachment=True, filename=name)


@login_required
@require_POST
def delete(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if not request.user.is_hr:
        raise PermissionDenied
    employee_pk = document.employee_id
    document.file.delete(save=False)
    document.delete()
    messages.success(request, "Document deleted.")
    return redirect("documents", employee_pk)
