from django.contrib import admin

from .models import Holiday, LeaveRequest, LeaveType

admin.site.register(LeaveType)
admin.site.register(LeaveRequest)
admin.site.register(Holiday)
