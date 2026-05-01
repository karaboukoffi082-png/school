"""URL configuration for the library_app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'livres', views.LivreViewSet, basename='livre')
router.register(r'emprunts', views.EmpruntViewSet, basename='emprunt')

urlpatterns = [
    path('', include(router.urls)),
]
