"""URL configuration for the grades app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'types-evaluation', views.TypeEvaluationViewSet, basename='type-evaluation')
router.register(r'evaluations', views.EvaluationViewSet, basename='evaluation')
router.register(r'notes', views.NoteViewSet, basename='note')

urlpatterns = [
    path('', include(router.urls)),
]
