from django.urls import path

from . import views

urlpatterns = [
    path("", views.timesheet, name="timesheet"),
    path("clock/", views.clock, name="clock"),
    path("<int:employee_pk>/", views.timesheet, name="employee_timesheet"),
    path("<int:employee_pk>/approve/<str:week>/", views.approve, name="timesheet_approve"),
]
