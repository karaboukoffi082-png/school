"""URL configuration for the activities app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'types', views.TypeActiviteViewSet, basename='type-activite')
router.register(r'activites', views.ActiviteViewSet, basename='activite')
router.register(r'participations', views.ParticipationViewSet, basename='participation')

urlpatterns = [
    path('', include(router.urls)),
]
