from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import (
    Section, Enrollment, ElectiveSwapRequest,
    Assignment, Submission, Message, Announcement, Lesson
)


class StudentSignUpForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30, required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'})
    )
    last_name = forms.CharField(
        max_length=30, required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'})
    )
    grade_level = forms.IntegerField(
        min_value=6, max_value=12, required=True,
        help_text='Enter your grade (9–12 for high school).',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '9'})
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Username'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm password'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile = user.profile
            profile.role = 'student'
            profile.grade_level = self.cleaned_data['grade_level']
            profile.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control', 'placeholder': 'Password'
    }))


class SectionForm(forms.ModelForm):
    class Meta:
        model = Section
        fields = ['course', 'semester', 'name', 'max_students']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-select'}),
            'semester': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'max_students': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['student', 'section']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'section': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)
        self.fields['student'].queryset = User.objects.filter(profile__role='student')
        if teacher:
            self.fields['section'].queryset = Section.objects.filter(teacher=teacher)


class ElectiveSwapRequestForm(forms.ModelForm):
    class Meta:
        model = ElectiveSwapRequest
        fields = ['from_section', 'to_section', 'reason']
        widgets = {
            'from_section': forms.Select(attrs={'class': 'form-select'}),
            'to_section': forms.Select(attrs={'class': 'form-select'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        student = kwargs.pop('student', None)
        semester = kwargs.pop('semester', None)
        super().__init__(*args, **kwargs)
        if student and semester:
            enrolled_ids = Enrollment.objects.filter(
                student=student, is_active=True,
                section__semester=semester,
                section__course__is_elective=True
            ).values_list('section_id', flat=True)
            self.fields['from_section'].queryset = Section.objects.filter(id__in=enrolled_ids)
            self.fields['to_section'].queryset = Section.objects.filter(
                semester=semester, course__is_elective=True
            ).exclude(id__in=enrolled_ids)


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['section', 'lesson', 'title', 'description', 'due_date', 'max_points', 'is_published']
        widgets = {
            'section': forms.Select(attrs={'class': 'form-select'}),
            'lesson': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'due_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'max_points': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)
        if teacher:
            self.fields['section'].queryset = Section.objects.filter(teacher=teacher)
            course_ids = Section.objects.filter(teacher=teacher).values_list('course_id', flat=True)
            self.fields['lesson'].queryset = Lesson.objects.filter(course_id__in=course_ids)
            self.fields['lesson'].required = False


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['content', 'file']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
            'file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class GradeSubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['grade', 'feedback']
        widgets = {
            'grade': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['recipient', 'subject', 'body', 'related_section']
        widgets = {
            'recipient': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'related_section': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['related_section'].required = False
        if user and hasattr(user, 'profile'):
            if user.profile.is_student:
                teacher_ids = Enrollment.objects.filter(
                    student=user, is_active=True
                ).values_list('section__teacher_id', flat=True)
                self.fields['recipient'].queryset = User.objects.filter(id__in=teacher_ids)
                section_ids = Enrollment.objects.filter(
                    student=user, is_active=True
                ).values_list('section_id', flat=True)
                self.fields['related_section'].queryset = Section.objects.filter(id__in=section_ids)
            elif user.profile.is_teacher:
                student_ids = Enrollment.objects.filter(
                    section__teacher=user, is_active=True
                ).values_list('student_id', flat=True)
                self.fields['recipient'].queryset = User.objects.filter(id__in=student_ids)
                self.fields['related_section'].queryset = Section.objects.filter(teacher=user)


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['section', 'title', 'body', 'is_pinned']
        widgets = {
            'section': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'is_pinned': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)
        if teacher:
            self.fields['section'].queryset = Section.objects.filter(teacher=teacher)
            self.fields['section'].required = True


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['course', 'title', 'content', 'order', 'is_published']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
