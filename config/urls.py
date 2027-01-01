from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("password/", auth.PasswordChangeView.as_view(template_name="form.html", success_url="/", extra_context={"title": "Change password"}), name="password"),
    path("people/", include("employees.urls")),
    path("reports/", include("reports.urls")),
    path("attendance/", include("attendance.urls")),
    path("tasks/", include("checklists.urls")),
    path("documents/", include("documents.urls")),
    path("", include("leave.urls")),
]
