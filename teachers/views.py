from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from accounts.decorators import teacher_required
from .models import Teacher
from .forms import GradeForm, AttendanceForm, BulkAttendanceForm, TimetableForm, AnnouncementForm
from courses.models import Course, Grade, Attendance, Timetable, Announcement
from students.models import Student
from django.utils import timezone
from datetime import datetime
from django.forms import ModelChoiceField
from typing import cast


@login_required
@teacher_required
def teacher_dashboard(request):
    try:
        teacher = Teacher.objects.get(user=request.user)
        courses = Course.objects.filter(teacher=teacher)
        
        # Calculate statistics
        total_students = 0
        total_grades_entered = 0
        total_attendance_records = 0
        
        for course in courses:
            total_students += course.students.count()
            total_grades_entered += Grade.objects.filter(course=course).count()
            total_attendance_records += Attendance.objects.filter(course=course).count()
        
        stats = {
            'total_courses': courses.count(),
            'total_students': total_students,
            'total_grades': total_grades_entered,
            'total_attendance': total_attendance_records
        }
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found. Please contact admin.")
        courses = []
        stats = {'total_courses': 0, 'total_students': 0, 'total_grades': 0, 'total_attendance': 0}

    return render(request, "teacher/dashboard.html", {"courses": courses, "stats": stats})


@login_required
@teacher_required
def enter_grades(request, course_id):

    course = get_object_or_404(Course, id=course_id)
    
    # Verify teacher owns this course
    try:
        teacher = Teacher.objects.get(user=request.user)
        if course.teacher != teacher:
            messages.error(request, "You don't have permission to enter grades for this course.")
            return redirect("teacher_dashboard")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    students = course.students.all()

    if request.method == "POST":
        for student in students:
            marks = request.POST.get(f"marks_{student.id}")
            grade_value = request.POST.get(f"grade_{student.id}")

            if marks and grade_value:
                try:
                    Grade.objects.update_or_create(
                        student=student,
                        course=course,
                        defaults={
                            "marks": float(marks),
                            "grade": grade_value
                        }
                    )
                except Exception as e:
                    messages.error(request, f"Error saving grade for {student.user.username}: {str(e)}")

        messages.success(request, "Grades saved successfully!")
        return redirect("view_grades", course_id=course_id)

    # Get existing grades and prepare student-grade pairs
    student_grades = []
    for student in students:
        try:
            grade = Grade.objects.get(student=student, course=course)
        except Grade.DoesNotExist:
            grade = None
        
        student_grades.append({
            'student': student,
            'grade': grade
        })

    return render(request, "teacher/enter_grades.html", {
        "course": course,
        "students": students,
        "student_grades": student_grades
    })


@login_required
@teacher_required
def view_grades(request, course_id):
    """View all grades for a course"""
    course = get_object_or_404(Course, id=course_id)
    
    # Verify teacher owns this course
    try:
        teacher = Teacher.objects.get(user=request.user)
        if course.teacher != teacher:
            messages.error(request, "You don't have permission to view these grades.")
            return redirect("teacher_dashboard")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    students = course.students.all()
    grades = Grade.objects.filter(course=course)
    
    # Create a list of student-grade pairs
    student_grades = []
    for student in students:
        grade = grades.filter(student=student).first()
        student_grades.append({
            'student': student,
            'grade': grade
        })

    return render(request, "teacher/view_grades.html", {
        "course": course,
        "student_grades": student_grades
    })


@login_required
@teacher_required
def edit_grade(request, grade_id):
    """Edit a single grade"""
    grade = get_object_or_404(Grade, id=grade_id)
    
    # Verify teacher owns this grade's course
    try:
        teacher = Teacher.objects.get(user=request.user)
        if grade.course.teacher != teacher:
            messages.error(request, "You don't have permission to edit this grade.")
            return redirect("teacher_dashboard")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")

    if request.method == "POST":
        form = GradeForm(request.POST, instance=grade)
        if form.is_valid():
            form.save()
            messages.success(request, "Grade updated successfully!")
            return redirect("view_grades", course_id=grade.course.pk)
    else:
        form = GradeForm(instance=grade)

    return render(request, "teacher/edit_grade.html", {
        "form": form,
        "grade": grade,
        "course": grade.course,
        "student": grade.student
    })


@login_required
@teacher_required
def mark_attendance(request, course_id):
    """Mark attendance for a course"""
    course = get_object_or_404(Course, id=course_id)
    students = course.students.all()
    
    # Verify teacher owns this course
    try:
        teacher = Teacher.objects.get(user=request.user)
        if course.teacher != teacher:
            messages.error(request, "You don't have permission to mark attendance for this course.")
            return redirect("teacher_dashboard")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    if request.method == "POST":
        form = BulkAttendanceForm(request.POST, students=students)
        if form.is_valid():
            attendance_date = form.cleaned_data['date']
            success_count = 0
            duplicate_count = 0
            error_count = 0
            
            for student in students:
                status = request.POST.get(f'attendance_{student.id}')
                if status:
                    try:
                        obj, created = Attendance.objects.update_or_create(
                            student=student,
                            course=course,
                            date=attendance_date,
                            defaults={'status': status}
                        )
                        success_count += 1
                    except IntegrityError as ie:
                        duplicate_count += 1
                        messages.warning(request, f"Attendance for {student.user.username} on {attendance_date} already exists.")
                    except Exception as e:
                        error_count += 1
                        messages.error(request, f"Error saving attendance for {student.user.username}: {str(e)}")
            
            if success_count > 0:
                messages.success(request, f"Attendance marked successfully for {attendance_date}! ({success_count} records saved)")
            if duplicate_count > 0:
                messages.info(request, f"Skipped {duplicate_count} duplicate attendance record(s).")
            return redirect("view_attendance", course_id=course_id)
    else:
        form = BulkAttendanceForm(students=students)
    
    return render(request, "teacher/mark_attendance.html", {
        "course": course,
        "students": students,
        "form": form
    })


@login_required
@teacher_required
def view_attendance(request, course_id):
    """View attendance records for a course"""
    course = get_object_or_404(Course, id=course_id)
    
    # Verify teacher owns this course
    try:
        teacher = Teacher.objects.get(user=request.user)
        if course.teacher != teacher:
            messages.error(request, "You don't have permission to view this course's attendance.")
            return redirect("teacher_dashboard")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    students = course.students.all()
    attendance_records = Attendance.objects.filter(course=course).order_by('-date', 'student')
    
    # Get unique dates for attendance
    dates = attendance_records.values_list('date', flat=True).distinct().order_by('-date')
    
    # Create a structured view: date -> student -> status
    attendance_data = []
    for date in dates:
        date_records = attendance_records.filter(date=date)
        attendance_by_status = {
            'date': date,
            'records': date_records,
            'present': date_records.filter(status='P').count(),
            'absent': date_records.filter(status='A').count(),
            'late': date_records.filter(status='L').count(),
        }
        attendance_data.append(attendance_by_status)
    
    # Calculate attendance percentage for each student
    student_attendance = []
    for student in students:
        total_records = attendance_records.filter(student=student).count()
        if total_records > 0:
            present_records = attendance_records.filter(
                student=student,
                status__in=['P', 'L']
            ).count()
            attendance_pct = round((present_records / total_records) * 100, 2)
        else:
            attendance_pct = 0
        
        student_attendance.append({
            'student': student,
            'total_classes': total_records,
            'attendance_percentage': attendance_pct
        })
    
    return render(request, "teacher/view_attendance.html", {
        "course": course,
        "students": students,
        "student_attendance": student_attendance,
        "attendance_data": attendance_data,
        "attendance_records": attendance_records
    })


@login_required
@teacher_required
def edit_attendance(request, attendance_id):
    """Edit a single attendance record"""
    attendance = get_object_or_404(Attendance, id=attendance_id)

    # Verify teacher owns this course
    try:
        teacher = Teacher.objects.get(user=request.user)
        if attendance.course.teacher != teacher:
            messages.error(request, "You don't have permission to edit this attendance.")
            return redirect("teacher_dashboard")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    if request.method == "POST":
        form = AttendanceForm(request.POST, instance=attendance)
        if form.is_valid():
            form.save()
            messages.success(request, "Attendance updated successfully!")
            return redirect("view_attendance", course_id=attendance.course.pk)
    else:
        form = AttendanceForm(instance=attendance)
    
    return render(request, "teacher/edit_attendance.html", {
        "form": form,
        "attendance": attendance,
        "course": attendance.course,
        "student": attendance.student
    })


@login_required
@teacher_required
def manage_timetable(request):
    """View and manage timetable entries for teacher's courses"""
    try:
        teacher = Teacher.objects.get(user=request.user)
        courses = Course.objects.filter(teacher=teacher)
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    timetable_entries = Timetable.objects.filter(course__in=courses).select_related('course')
    
    # Group by day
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
    
    return render(request, "teacher/timetable.html", {
        "timetable_by_day": timetable_by_day,
        "courses": courses,
    })


@login_required
@teacher_required
def add_timetable(request):
    """Add a new timetable entry"""
    try:
        teacher = Teacher.objects.get(user=request.user)
        courses = Course.objects.filter(teacher=teacher)
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    if request.method == "POST":
        form = TimetableForm(request.POST)
        cast(ModelChoiceField, form.fields['course']).queryset = courses
        if form.is_valid():
            entry = form.save(commit=False)
            if entry.course not in courses:
                messages.error(request, "Invalid course selection.")
                return redirect("manage_timetable")
            try:
                entry.save()
                messages.success(request, "Timetable entry added successfully!")
            except IntegrityError:
                messages.error(request, "This time slot already exists for this course.")
            return redirect("manage_timetable")
    else:
        form = TimetableForm()
        cast(ModelChoiceField, form.fields['course']).queryset = courses
    
    return render(request, "teacher/add_timetable.html", {
        "form": form,
        "courses": courses,
    })


@login_required
@teacher_required
def delete_timetable(request, entry_id):
    """Delete a timetable entry"""
    entry = get_object_or_404(Timetable, id=entry_id)
    
    try:
        teacher = Teacher.objects.get(user=request.user)
        if entry.course.teacher != teacher:
            messages.error(request, "You don't have permission to delete this entry.")
            return redirect("manage_timetable")
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    entry.delete()
    messages.success(request, "Timetable entry deleted successfully!")
    return redirect("manage_timetable")


@login_required
@teacher_required
def manage_announcements(request):
    """View and manage announcements"""
    try:
        teacher = Teacher.objects.get(user=request.user)
        courses = Course.objects.filter(teacher=teacher)
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    announcements = Announcement.objects.filter(author=request.user)
    
    return render(request, "teacher/announcements.html", {
        "announcements": announcements,
        "courses": courses,
    })


@login_required
@teacher_required
def add_announcement(request):
    """Create a new announcement"""
    try:
        teacher = Teacher.objects.get(user=request.user)
        courses = Course.objects.filter(teacher=teacher)
    except Teacher.DoesNotExist:
        messages.error(request, "Teacher profile not found.")
        return redirect("login")
    
    if request.method == "POST":
        form = AnnouncementForm(request.POST)
        course_field = cast(ModelChoiceField, form.fields['course'])
        course_field.queryset = courses
        course_field.required = False
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.author = request.user
            announcement.save()
            messages.success(request, "Announcement created successfully!")
            return redirect("manage_announcements")
    else:
        form = AnnouncementForm()
        course_field = cast(ModelChoiceField, form.fields['course'])
        course_field.queryset = courses
        course_field.required = False
    
    return render(request, "teacher/add_announcement.html", {
        "form": form,
    })


@login_required
@teacher_required
def delete_announcement(request, announcement_id):
    """Delete an announcement"""
    announcement = get_object_or_404(Announcement, id=announcement_id, author=request.user)
    announcement.delete()
    messages.success(request, "Announcement deleted successfully!")
    return redirect("manage_announcements")
