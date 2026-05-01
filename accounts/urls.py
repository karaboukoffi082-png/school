"""URL configuration for the accounts app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'users', views.UserViewSet, basename='user')
router.register(r'teacher-profiles', views.TeacherProfileViewSet, basename='teacher-profile')
router.register(r'parent-profiles', views.ParentProfileViewSet, basename='parent-profile')
router.register(r'role-permissions', views.RolePermissionViewSet, basename='role-permission')

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('my-permissions/', views.UserPermissionsView.as_view(), name='my-permissions'),
    path('', include(router.urls)),
]
