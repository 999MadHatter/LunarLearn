from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import (
    Profile, Semester, Course, Section, Enrollment, ElectiveSwapRequest,
    Lesson, Assignment, Submission, Message, Announcement
)


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'


class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff')
    list_filter = ('profile__role', 'is_staff', 'is_superuser')

    def get_role(self, obj):
        return obj.profile.role if hasattr(obj, 'profile') else '-'
    get_role.short_description = 'Role'


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'grade_level')
    list_filter = ('role', 'grade_level')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_current')
    list_filter = ('is_current',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'is_elective', 'grade_levels')
    list_filter = ('is_elective',)
    search_fields = ('code', 'title')


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'course', 'semester', 'teacher', 'enrolled_count', 'max_students')
    list_filter = ('semester', 'course__is_elective')
    search_fields = ('name', 'course__code', 'teacher__username')
    raw_id_fields = ('teacher',)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'section', 'enrolled_at', 'is_active')
    list_filter = ('is_active', 'section__semester')
    search_fields = ('student__username', 'section__course__code')
    raw_id_fields = ('student', 'section')


@admin.register(ElectiveSwapRequest)
class ElectiveSwapRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'from_section', 'to_section', 'status', 'created_at', 'reviewed_by')
    list_filter = ('status', 'semester')
    search_fields = ('student__username',)
    raw_id_fields = ('student', 'from_section', 'to_section', 'reviewed_by')
    readonly_fields = ('created_at',)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order', 'is_published')
    list_filter = ('course', 'is_published')
    ordering = ('course', 'order')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'section', 'due_date', 'max_points', 'is_published')
    list_filter = ('section__semester', 'is_published')
    search_fields = ('title',)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('student', 'assignment', 'submitted_at', 'grade', 'graded_by')
    list_filter = ('assignment__section__semester',)
    search_fields = ('student__username', 'assignment__title')
    raw_id_fields = ('student', 'assignment', 'graded_by')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'sender', 'recipient', 'sent_at', 'is_read')
    list_filter = ('is_read',)
    search_fields = ('subject', 'sender__username', 'recipient__username')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'section', 'created_at', 'is_pinned')
    list_filter = ('is_pinned', 'section')
    search_fields = ('title',)
