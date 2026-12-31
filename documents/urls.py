from django.urls import path

from . import views

urlpatterns = [
    path("employee/<int:employee_pk>/", views.index, name="documents"),
    path("<int:pk>/download/", views.download, name="document_download"),
    path("<int:pk>/delete/", views.delete, name="document_delete"),
]
