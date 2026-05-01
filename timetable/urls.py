"""URL configuration for the timetable app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'creneaux', views.CreneauHoraireViewSet, basename='creneau-horaire')
router.register(r'emploi-du-temps', views.EmploiDuTempsViewSet, basename='emploi-du-temps')
router.register(r'emplois', views.EmploiDuTempsViewSet, basename='emplois')
router.register(r'evenements', views.EvenementViewSet, basename='evenement')

urlpatterns = [
    path('', include(router.urls)),
]
