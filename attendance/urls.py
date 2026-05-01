"""URL configuration for the attendance app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'eleves', views.PresenceEleveViewSet, basename='presence-eleve')
router.register(r'presences-eleves', views.PresenceEleveViewSet, basename='presences-eleves')
router.register(r'enseignants', views.PresenceEnseignantViewSet, basename='presence-enseignant')

urlpatterns = [
    path('', include(router.urls)),
]
