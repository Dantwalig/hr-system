from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from employees.models import Department, Employee

User = get_user_model()


class ChecklistTests(TestCase):
    def setUp(self):
        self.hr = User.objects.create_user("hr", role="hr_admin")
        self.worker = Employee.objects.create(
            user=User.objects.create_user("worker"), employee_number="1", job_title="Dev",
            department=Department.objects.create(name="Tech"), start_date=date(2026, 1, 1))
        self.url = f"/tasks/start/{self.worker.pk}/onboarding/"

    def test_hr_starts_checklist_once(self):
        self.client.force_login(self.hr)
        self.client.post(self.url)
        self.client.post(self.url)
        self.assertEqual(self.worker.tasks.count(), 4)

    def test_employee_only_completes_own_tasks(self):
        self.client.force_login(self.hr)
        self.client.post(self.url)
        self.client.force_login(self.worker.user)
        hr_task = self.worker.tasks.filter(owner="hr").first()
        self.assertEqual(self.client.post(f"/tasks/{hr_task.pk}/complete/").status_code, 403)
        own = self.worker.tasks.get(owner="employee")
        self.assertEqual(self.client.post(f"/tasks/{own.pk}/complete/").status_code, 302)
        self.assertEqual(self.client.get("/tasks/").status_code, 200)
