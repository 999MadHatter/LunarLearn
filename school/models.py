from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Q, UniqueConstraint
from django.utils import timezone


class Profile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
        ('admin', 'Admin'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    grade_level = models.PositiveSmallIntegerField(null=True, blank=True, help_text='9-12 for high school.')
    avatar = models.CharField(max_length=500, blank=True, default='')

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.role})"

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_teacher(self):
        return self.role == 'teacher'

    @property
    def is_admin(self):
        return self.role == 'admin'


class Semester(models.Model):
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.name

    def clean(self):
        if self.start_date and self.end_date and self.start_date >= self.end_date:
            raise ValidationError('End date must be after start date.')


class Course(models.Model):
    title = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    is_elective = models.BooleanField(default=False, help_text='Electives can be swapped by students once per semester.')
    grade_levels = models.CharField(max_length=50, blank=True, help_text="e.g. '9,10,11,12'")

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code}: {self.title}"


class Section(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sections')
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='sections')
    teacher = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='teaching_sections',
        limit_choices_to={'profile__role': 'teacher'},
    )
    co_teachers = models.ManyToManyField(
        User, blank=True, related_name='co_teaching_sections',
        help_text='Extra teachers who can help this class',
    )
    name = models.CharField(max_length=100, help_text='e.g. Period 3 or Section A')
    display_name = models.CharField(
        max_length=200, blank=True, default='',
        help_text='Friendly name students see, e.g. Algebra I — Period 2',
    )
    max_students = models.PositiveIntegerField(default=30)
    meet_url = models.URLField(blank=True, help_text='Google Meet link for live classes')

    class Meta:
        unique_together = [('course', 'semester', 'name')]
        ordering = ['course__code', 'name']

    def __str__(self):
        label = self.display_name or self.name
        teacher_name = self.teacher.get_full_name() if self.teacher else 'Unassigned'
        return f"{self.course.code} – {label} ({self.semester.name}) – {teacher_name}"

    @property
    def enrolled_count(self):
        return self.enrollments.filter(is_active=True).count()

    def student_label(self):
        return self.display_name or self.course.title


class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments', limit_choices_to={'profile__role': 'student'})
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [('student', 'section')]
        ordering = ['section__course__code']

    def __str__(self):
        return f"{self.student.username} in {self.section}"


class ElectiveSwapRequest(models.Model):
    STATUS_CHOICES = [('pending', 'Pending'), ('approved', 'Approved'), ('denied', 'Denied')]
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='swap_requests', limit_choices_to={'profile__role': 'student'})
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='swap_requests')
    from_section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='swap_requests_from')
    to_section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='swap_requests_to')
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_swaps')
    teacher_notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            UniqueConstraint(fields=['student', 'semester'], condition=Q(status='pending'), name='unique_pending_swap_per_student_semester')
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"Swap {self.student.username}: {self.from_section} → {self.to_section} ({self.status})"

    def clean(self):
        if self.from_section.semester_id != self.semester_id:
            raise ValidationError('From-section must belong to the chosen semester.')
        if self.to_section.semester_id != self.semester_id:
            raise ValidationError('To-section must belong to the chosen semester.')
        if not self.from_section.course.is_elective or not self.to_section.course.is_elective:
            raise ValidationError('Both sections must be electives.')
        if self.from_section_id == self.to_section_id:
            raise ValidationError('Cannot swap a section with itself.')


class Unit(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='units')
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['course', 'order', 'title']

    def __str__(self):
        return f"{self.course.code}: {self.title}"


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    unit = models.ForeignKey(Unit, on_delete=models.SET_NULL, null=True, blank=True, related_name='lessons')
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True, help_text='Lesson text / notes')
    video_url = models.URLField(blank=True, help_text='YouTube or other video URL for virtual learning')
    video_search_query = models.CharField(max_length=300, blank=True, help_text='Query used for auto video lookup')
    estimated_minutes = models.PositiveIntegerField(default=25)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['course', 'order', 'title']

    def __str__(self):
        return f"{self.course.code}: {self.title}"


class PreQuiz(models.Model):
    lesson = models.OneToOneField(Lesson, on_delete=models.CASCADE, related_name='prequiz')
    title = models.CharField(max_length=200, default='Pre-quiz')

    def __str__(self):
        return f"Pre-quiz: {self.lesson.title}"


class PreQuizQuestion(models.Model):
    prequiz = models.ForeignKey(PreQuiz, on_delete=models.CASCADE, related_name='questions')
    prompt = models.TextField()
    choice_a = models.CharField(max_length=300)
    choice_b = models.CharField(max_length=300)
    choice_c = models.CharField(max_length=300, blank=True)
    choice_d = models.CharField(max_length=300, blank=True)
    correct = models.CharField(max_length=1, default='A', help_text='A, B, C, or D')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']


class PreQuizAttempt(models.Model):
    prequiz = models.ForeignKey(PreQuiz, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prequiz_attempts')
    score = models.PositiveIntegerField(default=0)
    max_score = models.PositiveIntegerField(default=0)
    answers_json = models.TextField(blank=True, default='{}')
    completed_at = models.DateTimeField(auto_now_add=True)


class LessonProgress(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress_rows')
    read_done = models.BooleanField(default=False)
    video_done = models.BooleanField(default=False)
    prequiz_done = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('student', 'lesson')]


class Rubric(models.Model):
    title = models.CharField(max_length=200)
    instructions = models.TextField(blank=True, help_text='What the grader should look for')
    max_points = models.PositiveIntegerField(default=100)
    criteria_json = models.TextField(blank=True, default='[]', help_text='JSON list of {name, points, description}')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Assignment(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='assignments')
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True, related_name='assignments')
    rubric = models.ForeignKey(Rubric, on_delete=models.SET_NULL, null=True, blank=True, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date = models.DateTimeField()
    max_points = models.PositiveIntegerField(default=100)
    is_published = models.BooleanField(default=True)
    allow_auto_draft = models.BooleanField(default=False, help_text='Allow draft auto-score suggestions for teachers to review')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['due_date']

    def __str__(self):
        return f"{self.section} – {self.title}"

    @property
    def is_past_due(self):
        return timezone.now() > self.due_date


class Submission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions', limit_choices_to={'profile__role': 'student'})
    content = models.TextField(blank=True, help_text='Text answer or notes')
    file = models.FileField(upload_to='submissions/', null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    grade = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)
    graded_at = models.DateTimeField(null=True, blank=True)
    graded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='graded_submissions')
    draft_grade = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, help_text='Suggested score; not official until teacher confirms')
    draft_feedback = models.TextField(blank=True)
    draft_source = models.CharField(max_length=40, blank=True, default='', help_text='e.g. rule_based, teacher, future_ai')

    class Meta:
        unique_together = [('assignment', 'student')]
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.student.username} – {self.assignment.title}"


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    subject = models.CharField(max_length=200)
    body = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    related_section = models.ForeignKey(Section, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages')

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f"From {self.sender.username} to {self.recipient.username}: {self.subject}"


class Announcement(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='announcements')
    section = models.ForeignKey(Section, on_delete=models.CASCADE, null=True, blank=True, related_name='announcements', help_text='Leave blank for school-wide (admins only).')
    title = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_pinned = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        scope = self.section if self.section else 'School-wide'
        return f"{scope}: {self.title}"


class ChatMessage(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    body = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_hidden = models.BooleanField(default=False, help_text='Teachers can hide inappropriate messages')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author.username}: {self.body[:40]}"


class LiveSession(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='live_sessions')
    title = models.CharField(max_length=200, default='Live class')
    starts_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=45)
    meet_url = models.URLField(blank=True, help_text='Override section Meet link for this session')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['starts_at']

    def __str__(self):
        return f"{self.section.course.code}: {self.title} @ {self.starts_at}"

    @property
    def join_url(self):
        return self.meet_url or self.section.meet_url


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    ]
    session = models.ForeignKey(LiveSession, on_delete=models.CASCADE, related_name='attendance')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendance_records', limit_choices_to={'profile__role': 'student'})
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    notes = models.CharField(max_length=255, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [('session', 'student')]

    def __str__(self):
        return f"{self.student.username} – {self.session} – {self.status}"


class TeacherSettings(models.Model):
    teacher = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_settings')
    chat_enabled = models.BooleanField(default=True)
    chat_block_links = models.BooleanField(default=True)
    chat_max_per_10min = models.PositiveIntegerField(default=20)
    games_unlocked = models.BooleanField(default=False, help_text='Students can open the games area')
    tools_enabled = models.BooleanField(default=True)
    elective_swaps_enabled = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Settings for {self.teacher.username}"
