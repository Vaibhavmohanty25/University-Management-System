from django import forms
from courses.models import Grade, Attendance, Timetable, Announcement


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['marks', 'grade']
        widgets = {
            'marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.5',
                'min': '0',
                'max': '100'
            }),
            'grade': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., A, B, C, D, F'
            })
        }


class BulkGradeForm(forms.Form):
    def __init__(self, *args, students=None, **kwargs):
        super().__init__(*args, **kwargs)
        if students:
            for student in students:
                self.fields[f'marks_{student.id}'] = forms.DecimalField(
                    required=False,
                    decimal_places=2,
                    widget=forms.NumberInput(attrs={
                        'class': 'form-control',
                        'step': '0.5',
                        'min': '0',
                        'max': '100',
                        'placeholder': 'Marks'
                    })
                )
                self.fields[f'grade_{student.id}'] = forms.CharField(
                    required=False,
                    max_length=2,
                    widget=forms.TextInput(attrs={
                        'class': 'form-control',
                        'placeholder': 'Grade'
                    })
                )


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['status', 'date']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control',
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            })
        }
    

class BulkAttendanceForm(forms.Form):
    date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label='Attendance Date'
    )
    
    def __init__(self, *args, students=None, **kwargs):
        super().__init__(*args, **kwargs)
        if students:
            for student in students:
                self.fields[f'attendance_{student.id}'] = forms.ChoiceField(
                    required=True,
                    choices=Attendance.ATTENDANCE_CHOICES,
                    widget=forms.Select(attrs={
                        'class': 'form-control',
                    }),
                    label=f'{student.user.username}'
                )


class TimetableForm(forms.ModelForm):
    class Meta:
        model = Timetable
        fields = ['course', 'day', 'start_time', 'end_time', 'room']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-control'}),
            'day': forms.Select(attrs={'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'room': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Room 101'}),
        }


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content', 'course', 'priority', 'is_global']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Announcement Title'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write your announcement here...'}),
            'course': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'is_global': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
