from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import (
    Profile, Semester, Course, Section, Enrollment, ElectiveSwapRequest,
    Lesson, Assignment, Submission, Message, Announcement, ChatMessage,
)


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0


class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff')
    list_filter = ('profile__role', 'is_staff', 'is_active')

    @admin.display(description='Role')
    def get_role(self, obj):
        return getattr(getattr(obj, 'profile', None), 'role', '—')


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'grade_level')
    list_filter = ('role', 'grade_level')
    search_fields = ('user__username', 'user__email')


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_current')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'is_elective', 'grade_levels')
    list_filter = ('is_elective',)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('course', 'name', 'semester', 'teacher', 'enrolled_count', 'meet_url')
    list_filter = ('semester',)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'section', 'is_active', 'enrolled_at')
    list_filter = ('is_active',)


@admin.register(ElectiveSwapRequest)
class ElectiveSwapRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'from_section', 'to_section', 'status', 'created_at')
    list_filter = ('status',)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order', 'is_published')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'section', 'due_date', 'max_points', 'is_published')


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'submitted_at', 'grade')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'sender', 'recipient', 'sent_at', 'is_read')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'section', 'author', 'is_pinned', 'created_at')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('author', 'body', 'created_at', 'is_hidden')
    list_filter = ('is_hidden',)


admin.site.site_header = "Subject · APA Admin"
admin.site.site_title = "Subject Admin"
admin.site.index_title = "Anderson Preparatory Academy"
