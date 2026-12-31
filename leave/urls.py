from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("leave/new/", views.request_leave, name="leave_new"),
    path("leave/<int:pk>/<str:action>/", views.decide, name="leave_decide"),
]
