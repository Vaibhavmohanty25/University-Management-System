from django.shortcuts import render,redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from .forms import UserRegistrationForm
from .decorators import admin_required, student_required
from students.models import Student
from courses.models import Grade, Course, Attendance, Timetable, Announcement
from django.contrib.auth.decorators import login_required

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        
    else:
        form = AuthenticationForm()
        
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect("login")

@login_required
def dashboard(request):
    if request.user.is_superuser:
        # Admin stats
        total_students = Student.objects.count()
        total_courses = Course.objects.count()
        total_announcements = Announcement.objects.count()
        from teachers.models import Teacher
        total_teachers = Teacher.objects.count()
        
        admin_stats = {
            'total_students': total_students,
            'total_teachers': total_teachers,
            'total_courses': total_courses,
            'total_announcements': total_announcements,
        }
        announcements = Announcement.objects.all()[:5]
        return render(request, 'admin/dashboard.html', {
            'admin_stats': admin_stats,
            'announcements': announcements, })

    if hasattr(request.user, 'role') and request.user.role:
        role = request.user.role.upper()
        
        if role == 'STUDENT':
            student = Student.objects.get(user=request.user)
            grades = Grade.objects.filter(student=student)
            courses = Course.objects.filter(students=student)
            
            course_attendance = []
            for course in courses:
                attendance_pct = course.get_attendance_percentage(student)
                course_attendance.append({
                    'course': course,
                    'attendance_percentage': attendance_pct
                })
            
            total_courses = courses.count()
            total_grades = grades.count()
            avg_marks = 0
            if total_grades > 0:
                avg_marks = round(sum(g.marks for g in grades) / total_grades, 2)
            
            total_attendance_records = Attendance.objects.filter(student=student).count()
            
            stats = {
                'total_courses': total_courses,
                'total_grades': total_grades,
                'avg_marks': avg_marks,
                'total_attendance': total_attendance_records
            }
            
            # Timetable for student
            timetable_entries = Timetable.objects.filter(course__in=courses).select_related('course')
            days_order = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']
            day_names = dict(Timetable.DAY_CHOICES)
            timetable_by_day = []
            for day_code in days_order:
                entries = timetable_entries.filter(day=day_code)
                if entries.exists():
                    timetable_by_day.append({
                        'day_code': day_code,
                        'day_name': day_names[day_code],
                        'entries': entries
                    })
            
            # Announcements for student's courses + global
            announcements = Announcement.objects.filter(
                course__in=courses
            ) | Announcement.objects.filter(is_global=True)
            announcements = announcements.distinct().order_by('-created_at')[:10]
            
            context = {
                "student": student,
                "courses": courses,
                "course_attendance": course_attendance,
                "grades": grades,
                "stats": stats,
                "timetable_by_day": timetable_by_day,
                "announcements": announcements,
            }
            return render(request, "student/dashboard.html", context)
        elif role == 'TEACHER':
            return redirect('teacher_dashboard')
        elif role == 'ADMIN':
            return render(request, 'admin/dashboard.html')
    
    return redirect('login')


@login_required
def profile_view(request):
    """User profile page"""
    context = {'user': request.user}
    
    if hasattr(request.user, 'role') and request.user.role:
        role = request.user.role.upper()
        if role == 'STUDENT':
            try:
                student = Student.objects.get(user=request.user)
                courses = Course.objects.filter(students=student)
                grades = Grade.objects.filter(student=student)
                context['student'] = student
                context['courses'] = courses
                context['grades'] = grades
            except Student.DoesNotExist:
                pass
        elif role == 'TEACHER':
            try:
                from teachers.models import Teacher
                teacher = Teacher.objects.get(user=request.user)
                courses = Course.objects.filter(teacher=teacher)
                context['teacher'] = teacher
                context['courses'] = courses
            except:
                pass
    
    return render(request, 'profile.html', context)
