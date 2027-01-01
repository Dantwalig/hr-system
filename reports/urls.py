from django.urls import path

from . import views

urlpatterns = [
    path("", views.overview, name="reports"),
    path("employees.csv", views.employees_csv, name="employees_csv"),
    path("leave.csv", views.leave_csv, name="leave_csv"),
]
