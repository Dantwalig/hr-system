from django.contrib.auth import get_user_model
from django.test import TestCase

from audit.models import Entry

from .views import safe

User = get_user_model()


class ReportTests(TestCase):
    def test_only_hr_sees_reports(self):
        self.client.force_login(User.objects.create_user("worker"))
        self.assertEqual(self.client.get("/reports/").status_code, 403)
        self.client.force_login(User.objects.create_user("hr", role="hr_admin"))
        for url in ["/reports/", "/reports/employees.csv", "/reports/leave.csv"]:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_formulas_are_neutralised(self):
        self.assertEqual(safe("=1+1"), "'=1+1")

    def test_changes_are_audited(self):
        user = User.objects.create_user("new")
        self.assertTrue(Entry.objects.filter(model="accounts.User", object_id=str(user.pk), action="created").exists())
