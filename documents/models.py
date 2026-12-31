from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

from employees.models import Employee


def max_size(file):
    if file.size > 5 * 1024 * 1024:
        raise ValidationError("The file must be 5 MB or smaller.")


class Document(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="documents")
    title = models.CharField(max_length=150)
    file = models.FileField(
        upload_to="documents/%Y/",
        validators=[FileExtensionValidator(["pdf", "png", "jpg", "jpeg", "docx"]), max_size],
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.title
