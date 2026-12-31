from django.urls import path

from . import views

urlpatterns = [
    path("", views.directory, name="directory"),
    path("new/", views.edit, name="employee_new"),
    path("<int:pk>/", views.profile, name="profile"),
    path("<int:pk>/edit/", views.edit, name="employee_edit"),
]
