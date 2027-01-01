from django.contrib import admin

from .models import Approval, Record

admin.site.register(Record)
admin.site.register(Approval)
