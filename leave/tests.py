from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from employees.models import Department, Employee

from .forms import LeaveForm
from .models import Holiday, LeaveRequest, LeaveType, working_days

User = get_user_model()


class LeaveTests(TestCase):
    def setUp(self):
        dept = Department.objects.create(name="Tech")
        def make(name, manager=None):
            return Employee.objects.create(
                user=User.objects.create_user(name), employee_number=name, job_title="Dev",
                department=dept, manager=manager, start_date=date(2026, 1, 1))
        self.boss = make("boss")
        self.worker = make("worker", self.boss)
        self.annual = LeaveType.objects.get(name="Annual")

    def request(self):
        return LeaveRequest.objects.create(
            employee=self.worker, leave_type=self.annual,
            start_date=date(2027, 3, 1), end_date=date(2027, 3, 5))

    def test_weekends_are_not_counted(self):
        self.assertEqual(working_days(date(2027, 3, 5), date(2027, 3, 8)), 2)

    def test_overlap_is_rejected(self):
        self.request()
        form = LeaveForm(
            {"leave_type": self.annual.pk, "start_date": "2027-03-05", "end_date": "2027-03-09"},
            employee=self.worker)
        self.assertFalse(form.is_valid())

    def test_only_manager_or_hr_can_approve(self):
        leave = self.request()
        url = f"/leave/{leave.pk}/approve/"
        self.client.force_login(self.worker.user)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.boss.user)
        self.assertEqual(self.client.post(url).status_code, 302)
        leave.refresh_from_db()
        self.assertEqual(leave.status, "approved")

    def test_pages_load(self):
        self.client.force_login(self.worker.user)
        for url in ["/", "/leave/new/", "/people/", f"/people/{self.boss.pk}/"]:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_holidays_are_not_counted(self):
        Holiday.objects.create(date=date(2027, 3, 3), name="Test holiday")
        self.assertEqual(self.request().days, 4)
