from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from .models import Employee

User = get_user_model()


class EmployeeForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    role = forms.ChoiceField(choices=User.Role.choices)
    password = forms.CharField(widget=forms.PasswordInput, required=False, label="Temporary password")

    class Meta:
        model = Employee
        exclude = ["user"]
        widgets = {"start_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            for name in ["first_name", "last_name", "email", "role"]:
                self.initial[name] = getattr(self.instance.user, name)
            del self.fields["password"]
            self.fields["manager"].queryset = Employee.objects.exclude(pk=self.instance.pk)
        else:
            self.fields["password"].required = True

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        others = User.objects.filter(username=email)
        if self.instance.pk:
            others = others.exclude(pk=self.instance.user_id)
        if others.exists():
            raise forms.ValidationError("Another account already uses this email.")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password

    @transaction.atomic
    def save(self, commit=True):
        data = self.cleaned_data
        user = self.instance.user if self.instance.pk else User()
        user.username = user.email = data["email"]
        user.first_name, user.last_name = data["first_name"], data["last_name"]
        user.role = data["role"]
        user.is_active = data["is_active"]
        if "password" in data:
            user.set_password(data["password"])
        user.save()
        self.instance.user = user
        return super().save(commit)
