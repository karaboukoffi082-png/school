"""URL configuration for the discipline app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'types', views.TypeSanctionViewSet, basename='type-sanction')
router.register(r'sanctions', views.SanctionViewSet, basename='sanction')

urlpatterns = [
    path('', include(router.urls)),
]
