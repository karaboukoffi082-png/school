"""URL configuration for the subjects app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'matieres', views.MatiereViewSet, basename='matiere')
router.register(r'affectations', views.AffectationViewSet, basename='affectation')

urlpatterns = [
    path('', include(router.urls)),
]
