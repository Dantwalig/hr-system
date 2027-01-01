from django.contrib import admin

from .models import Task, TemplateTask

admin.site.register(TemplateTask)
admin.site.register(Task)
