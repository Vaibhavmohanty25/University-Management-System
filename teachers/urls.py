from django.urls import path
from django.shortcuts import redirect
from . import views

urlpatterns = [
    path('', lambda request: redirect('login')),
    path('dashboard/', views.teacher_dashboard, name="teacher_dashboard"),
    path('enter-grades/<int:course_id>/', views.enter_grades, name="enter_grades"),
    path('view-grades/<int:course_id>/', views.view_grades, name="view_grades"),
    path('edit-grade/<int:grade_id>/', views.edit_grade, name="edit_grade"),
    path('mark-attendance/<int:course_id>/', views.mark_attendance, name="mark_attendance"),
    path('view-attendance/<int:course_id>/', views.view_attendance, name="view_attendance"),
    path('edit-attendance/<int:attendance_id>/', views.edit_attendance, name="edit_attendance"),
    path('timetable/', views.manage_timetable, name="manage_timetable"),
    path('timetable/add/', views.add_timetable, name="add_timetable"),
    path('timetable/delete/<int:entry_id>/', views.delete_timetable, name="delete_timetable"),
    path('announcements/', views.manage_announcements, name="manage_announcements"),
    path('announcements/add/', views.add_announcement, name="add_announcement"),
    path('announcements/delete/<int:announcement_id>/', views.delete_announcement, name="delete_announcement"),
]
