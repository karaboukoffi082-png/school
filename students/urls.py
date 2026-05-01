"""URL configuration for the students app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'dossiers', views.DossierScolaireViewSet, basename='dossier-scolaire')
router.register(r'histoires', views.HistoriqueScolaireViewSet, basename='historique-scolaire')

urlpatterns = [
    path('', include(router.urls)),
]
