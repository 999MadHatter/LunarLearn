from django.urls import path
from . import views
from . import views_extra
from .signup_disabled import signup_disabled
from . import setup_views
from . import views_section_hub
from . import views_chat
from .views_dashboard_router import dashboard
from .views_login import login_view, logout_view
from . import views_teacher
from . import views_games
from . import views_gradebook
from .views_home import home
from .views_courses import course_library
from .views_seed_catalog import seed_catalog_view
from .views_seed_curriculum import seed_curriculum_view
from . import views_lesson
from . import views_course_map

urlpatterns = [
    path('', home, name='home'),
    path('health/', views.health, name='health'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('signup/', signup_disabled, name='signup'),
    path('dashboard/', dashboard, name='dashboard'),
    path('courses/', course_library, name='courses'),
    path('catalog/', course_library, name='catalog'),
    path('setup/migrate/', setup_views.migrate_status, name='setup_migrate'),
    path('setup/seed-demo/', views.seed_demo_view, name='seed_demo'),
    path('setup/seed-catalog/', seed_catalog_view, name='seed_catalog'),
    path('setup/seed-curriculum/', seed_curriculum_view, name='seed_curriculum'),
    path('setup/make-me-teacher/', setup_views.make_me_teacher, name='make_me_teacher'),
    path('setup/make-me-admin/', setup_views.make_me_admin, name='make_me_admin'),
    path('setup/bootstrap/', setup_views.bootstrap_admin, name='bootstrap_admin'),

    path('classroom/', views_extra.classroom, name='classroom'),
    path('tools/', views_extra.tools, name='tools'),
    path('games/', views_games.games, name='games'),
    path('chatroom/', views_chat.chatroom, name='chatroom'),
    path('scores/', views_extra.my_scores, name='my_scores'),
    path('settings/', views_extra.settings_view, name='settings'),

    path('section/<int:section_id>/map/', views_course_map.course_map, name='course_map'),
    path('lesson/<int:lesson_id>/', views_lesson.lesson_player, name='lesson_player'),
    path('teacher/lesson/<int:lesson_id>/auto-video/', views_lesson.teacher_auto_video, name='teacher_auto_video'),

    path('teacher/students/new/', views_extra.teacher_create_student, name='teacher_create_student'),
    path('teacher/claim/', views_extra.claim_sections, name='claim_sections'),
    path('teacher/class/new/', views_teacher.teacher_create_class, name='teacher_create_class'),
    path('teacher/settings/', views_teacher.teacher_settings, name='teacher_settings'),
    path('teacher/section/<int:section_id>/enroll/', setup_views.enroll_student, name='enroll_student'),
    path('teacher/section/<int:section_id>/gradebook/', views_gradebook.section_gradebook, name='section_gradebook'),

    path('section/<int:section_id>/', views.student_section_detail, name='student_section_detail'),
    path('swap/request/', views.request_swap, name='request_swap'),
    path('assignment/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),

    path('teacher/section/<int:section_id>/roster/', views_section_hub.section_roster, name='section_roster'),
    path('teacher/swap/<int:swap_id>/', views.review_swap, name='review_swap'),
    path('teacher/assignment/new/', views.create_assignment, name='create_assignment'),
    path('teacher/lesson/new/', views.create_lesson, name='create_lesson'),
    path('teacher/announcement/new/', views.create_announcement, name='create_announcement'),
    path('teacher/submission/<int:submission_id>/grade/', views.grade_submission, name='grade_submission'),

    path('messages/', views.inbox, name='inbox'),
    path('messages/send/', views.send_message, name='send_message'),
    path('messages/<int:message_id>/', views.view_message, name='view_message'),
]
