from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),

    # Dashboard (role-aware)
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Student
    path('student/section/<int:section_id>/', views.student_section_detail, name='student_section_detail'),
    path('student/assignment/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),
    path('student/swap/', views.request_swap, name='request_swap'),

    # Teacher
    path('teacher/sections/', views.manage_sections, name='manage_sections'),
    path('teacher/sections/create/', views.create_section, name='create_section'),
    path('teacher/section/<int:section_id>/roster/', views.section_roster, name='section_roster'),
    path('teacher/section/<int:section_id>/enroll/', views.enroll_student, name='enroll_student'),
    path('teacher/swap/<int:swap_id>/', views.review_swap, name='review_swap'),
    path('teacher/assignment/create/', views.create_assignment, name='create_assignment'),
    path('teacher/submission/<int:submission_id>/grade/', views.grade_submission, name='grade_submission'),
    path('teacher/announcement/create/', views.create_announcement, name='create_announcement'),
    path('teacher/lesson/create/', views.create_lesson, name='create_lesson'),

    # Messaging
    path('messages/', views.inbox, name='inbox'),
    path('messages/send/', views.send_message, name='send_message'),
    path('messages/<int:message_id>/', views.view_message, name='view_message'),
]
