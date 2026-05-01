"""URL configuration for the bulletins app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'types', views.TypeBulletinViewSet, basename='type-bulletin')
router.register(r'templates', views.BulletinTemplateViewSet, basename='bulletin-template')
router.register(r'bulletins', views.BulletinViewSet, basename='bulletin')
router.register(r'details', views.DetailBulletinViewSet, basename='detail-bulletin')
router.register(r'etablissement', views.EtablissementViewSet, basename='etablissement')

urlpatterns = [
    path('', include(router.urls)),
]
