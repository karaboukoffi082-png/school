"""URL configuration for the school_classes app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'niveaux', views.NiveauViewSet, basename='niveau')
router.register(r'series', views.SerieViewSet, basename='serie')
router.register(r'classes', views.ClasseViewSet, basename='classe')
router.register(r'inscriptions', views.InscriptionViewSet, basename='inscription')

urlpatterns = [
    path('', include(router.urls)),
]
