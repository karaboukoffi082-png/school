"""
URL configuration for smart_school project.

Smart School ERP - Système de gestion scolaire
API v1
"""

from django.contrib import admin
from django.urls import path, include
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from rest_framework_simplejwt.views import TokenRefreshView

from . import views
from accounts.views import EmailTokenObtainPairView

# ── Swagger / OpenAPI schema ────────────────────────────────────────────

schema_view = get_schema_view(
    openapi.Info(
        title='Smart School ERP API',
        default_version='v1',
        description="""
        API complète pour le système de gestion scolaire **Smart School ERP**.

        ## Authentification
        Utilisez JWT Bearer tokens. Obtenez un token via `POST /api/v1/token/`.
        """,
        contact=openapi.Contact(email='admin@smartschool.ci'),
        license=openapi.License(name='Propriétaire'),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

# ── URL patterns ────────────────────────────────────────────────────────

urlpatterns = [
    # Django admin
    path('admin/', admin.site.urls),

    # ── Template views ──────────────────────────────────────────────────
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),

    # Students
    path('students/', views.students_list, name='students_list'),
    path('students/create/', views.students_create, name='students_create'),
    path('students/<int:pk>/', views.students_detail, name='students_detail'),
    path('students/<int:pk>/edit/', views.students_edit, name='students_edit'),

    # Classes
    path('classes/', views.classes_list, name='classes_list'),
    path('classes/create/', views.classes_create, name='classes_create'),
    path('classes/<int:pk>/', views.classes_detail, name='classes_detail'),
    path('classes/<int:pk>/edit/', views.classes_edit, name='classes_edit'),

    # Teachers
    path('teachers/', views.teachers_list, name='teachers_list'),
    path('teachers/create/', views.teachers_create, name='teachers_create'),
    path('teachers/<int:pk>/', views.teachers_detail, name='teachers_detail'),
    path('teachers/<int:pk>/edit/', views.teachers_edit, name='teachers_edit'),

    # Subjects
    path('subjects/', views.subjects_list, name='subjects_list'),
    path('subjects/create/', views.subjects_create, name='subjects_create'),
    path('subjects/<int:pk>/edit/', views.subjects_edit, name='subjects_edit'),

    # Timetable
    path('timetable/', views.timetable, name='timetable'),

    # Attendance
    path('attendance/', views.attendance_index, name='attendance'),
    path('attendance/report/', views.attendance_report, name='attendance_report'),

    # Grades
    path('grades/', views.grades_index, name='grades'),
    path('grades/report/', views.grades_report, name='grades_report'),

    # Exams
    path('exams/', views.exams_index, name='exams'),

    # Bulletins
    path('bulletins/', views.bulletins_index, name='bulletins'),
    path('bulletins/<int:pk>/', views.bulletins_view, name='bulletin_view'),

    # Finance
    path('finance/', views.finance_index, name='finance'),

    # Library
    path('library/', views.library_index, name='library'),

    # Discipline
    path('discipline/', views.discipline_index, name='discipline'),

    # Activities
    path('activities/', views.activities_list, name='activities'),

    # Communication
    path('communication/', views.communication_index, name='communication'),

    # Documents
    path('documents/', views.documents_index, name='documents'),

    # Permissions
    path('permissions/', views.permissions_index, name='permissions'),

    # ── API v1 ──────────────────────────────────────────────────────────
    path('api/v1/', include([
        # JWT authentication
        path('token/', EmailTokenObtainPairView.as_view(), name='token-obtain-pair'),
        path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),

        # Apps
        path('accounts/', include('accounts.urls')),
        path('classes/', include('school_classes.urls')),
        path('subjects/', include('subjects.urls')),
        path('students/', include('students.urls')),
        path('attendance/', include('attendance.urls')),
        path('grades/', include('grades.urls')),
        path('exams/', include('exams.urls')),
        path('bulletins/', include('bulletins.urls')),
        path('finance/', include('finance.urls')),
        path('timetable/', include('timetable.urls')),
        path('activities/', include('activities.urls')),
        path('library/', include('library_app.urls')),
        path('discipline/', include('discipline.urls')),
        path('communication/', include('communication.urls')),
        path('documents/', include('documents.urls')),
        path('dashboard/', include('dashboard.urls')),
    ])),

    # API documentation (Swagger / ReDoc)
    path(
        'swagger/',
        schema_view.with_ui('swagger', cache_timeout=0),
        name='schema-swagger-ui',
    ),
    path(
        'redoc/',
        schema_view.with_ui('redoc', cache_timeout=0),
        name='schema-redoc',
    ),
    path(
        'schema/',
        schema_view.without_ui(cache_timeout=0),
        name='schema-json',
    ),
]
