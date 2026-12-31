from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from employees.models import Department, Employee

User = get_user_model()


class DocumentAccessTests(TestCase):
    def test_colleague_cannot_open_documents(self):
        dept = Department.objects.create(name="Tech")
        owner, other = [
            Employee.objects.create(
                user=User.objects.create_user(n), employee_number=n, job_title="Dev",
                department=dept, start_date=date(2026, 1, 1))
            for n in ["owner", "other"]
        ]
        url = f"/documents/employee/{owner.pk}/"
        self.client.force_login(other.user)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(owner.user)
        self.assertEqual(self.client.get(url).status_code, 200)
