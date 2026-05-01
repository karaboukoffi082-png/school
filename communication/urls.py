"""URL configuration for the communication app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'types-notification', views.TypeNotificationViewSet, basename='type-notification')
router.register(r'notifications', views.NotificationViewSet, basename='notification')
router.register(r'messages', views.MessageContactViewSet, basename='message-contact')

urlpatterns = [
    path('', include(router.urls)),
]
