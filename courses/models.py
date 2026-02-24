from django.db import models
from django.db.models import QuerySet
from teachers.models import Teacher
from students.models import Student
from django.utils import timezone
from django.conf import settings


class Course(models.Model):
    course_name = models.CharField(max_length=200)
    course_code = models.CharField(max_length=20, unique=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True)
    students = models.ManyToManyField(Student, related_name="courses", blank=True)
    credits = models.IntegerField(default=3)
    description = models.TextField(blank=True, default='')
    
    attendance_records: QuerySet

    def __str__(self):
        return self.course_name
    
    def get_attendance_percentage(self, student):
        """Calculate attendance percentage for a student in this course"""
        total_records = self.attendance_records.filter(student=student).count()
        if total_records == 0:
            return 0
        
        present_records = self.attendance_records.filter(
            student=student, 
            status__in=['P', 'L']
        ).count()
        
        percentage = (present_records / total_records) * 100
        return round(percentage, 2)
    

class Grade(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    marks = models.FloatField()
    grade = models.CharField(max_length=2)

    def __str__(self):
        return f"{self.student} - {self.course}"


class Attendance(models.Model):
    """Model to record student attendance in courses"""
    ATTENDANCE_CHOICES = (
        ('P', 'Present'),
        ('A', 'Absent'),
        ('L', 'Late'),
    )
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=1, choices=ATTENDANCE_CHOICES, default='P')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('student', 'course', 'date')
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.student} - {self.course} - {self.date} ({self.get_status_display()})"  # type: ignore[attr-defined]


class Timetable(models.Model):
    """Weekly timetable entries for courses"""
    DAY_CHOICES = (
        ('MON', 'Monday'),
        ('TUE', 'Tuesday'),
        ('WED', 'Wednesday'),
        ('THU', 'Thursday'),
        ('FRI', 'Friday'),
        ('SAT', 'Saturday'),
    )
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='timetable_entries')
    day = models.CharField(max_length=3, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=50, blank=True, default='')
    
    class Meta:
        ordering = ['day', 'start_time']
        unique_together = ('course', 'day', 'start_time')
    
    def __str__(self):
        return f"{self.course.course_name} - {self.get_day_display()} {self.start_time}-{self.end_time}"  # type: ignore[attr-defined]


class Announcement(models.Model):
    """Announcements from teachers or admin"""
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    )
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='announcements')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True, related_name='announcements')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_global = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
