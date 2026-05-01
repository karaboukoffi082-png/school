"""URL configuration for the exams app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'examens', views.ExamenViewSet, basename='examen')
router.register(r'plans', views.PlanExamenViewSet, basename='plan-examen')
router.register(r'deliberations', views.DeliberationViewSet, basename='deliberation')
router.register(r'pv', views.PVExamenViewSet, basename='pv-examen')

urlpatterns = [
    path('', include(router.urls)),
]
