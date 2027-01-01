from datetime import date, datetime, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from employees.models import Department, Employee

from .models import Approval, Record

User = get_user_model()


class AttendanceTests(TestCase):
    def setUp(self):
        self.worker = Employee.objects.create(
            user=User.objects.create_user("worker"), employee_number="1", job_title="Dev",
            department=Department.objects.create(name="Tech"), start_date=date(2026, 1, 1))

    def test_clock_in_twice_keeps_one_record(self):
        self.client.force_login(self.worker.user)
        for _ in range(2):
            self.client.post("/attendance/clock/", {"action": "in"})
        self.assertEqual(Record.objects.count(), 1)
        self.assertEqual(self.client.get("/attendance/").status_code, 200)

    def test_only_others_can_approve(self):
        start = timezone.make_aware(datetime(2026, 12, 21, 9))
        Record.objects.create(employee=self.worker, clock_in=start, clock_out=start + timedelta(hours=8))
        url = f"/attendance/{self.worker.pk}/approve/2026-12-21/"
        self.client.force_login(self.worker.user)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(User.objects.create_user("hr", role="hr_admin"))
        self.client.post(url)
        self.assertEqual(Approval.objects.count(), 1)
