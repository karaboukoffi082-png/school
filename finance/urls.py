"""URL configuration for the finance app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'types-frais', views.TypeFraisViewSet, basename='type-frais')
router.register(r'frais', views.FraisViewSet, basename='frais')
router.register(r'paiements', views.PaiementViewSet, basename='paiement')
router.register(r'rappels', views.RappelPaiementViewSet, basename='rappel-paiement')

urlpatterns = [
    path('', include(router.urls)),
]
