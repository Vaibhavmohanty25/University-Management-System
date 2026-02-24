from django.contrib import admin
from .models import Course, Grade, Attendance, Timetable, Announcement

admin.site.register(Course)
admin.site.register(Grade)
admin.site.register(Attendance)
admin.site.register(Timetable)
admin.site.register(Announcement)
