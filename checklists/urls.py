from django.urls import path

from . import views

urlpatterns = [
    path("", views.task_list, name="tasks"),
    path("<int:pk>/complete/", views.complete, name="task_complete"),
    path("start/<int:employee_pk>/<str:kind>/", views.start, name="checklist_start"),
]
