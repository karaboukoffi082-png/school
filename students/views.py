"""Views for the students app."""

import django_filters
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import DossierScolaire, HistoriqueScolaire
from .serializers import (
    DossierScolaireSerializer,
    HistoriqueScolaireSerializer,
)
from accounts.permissions import IsRole


class DossierScolaireFilter(django_filters.FilterSet):
    """Filter for DossierScolaireViewSet."""

    documents_complets = django_filters.BooleanFilter(field_name='documents_complets')

    class Meta:
        model = DossierScolaire
        fields = {
            'eleve': ['exact'],
            'documents_complets': ['exact'],
            'groupe_sanguin': ['exact'],
        }


class DossierScolaireViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student records."""

    queryset = DossierScolaire.objects.select_related('eleve').all()
    serializer_class = DossierScolaireSerializer
    filterset_class = DossierScolaireFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
        'parent_contact', 'parent_email',
    ]
    ordering_fields = ['created_at', 'updated_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'secretaire']),
            ]
        if self.action in ['list']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'censeur',
                    'secretaire', 'enseignant', 'parent',
                ]),
            ]
        return [IsAuthenticated()]


class HistoriqueScolaireFilter(django_filters.FilterSet):
    """Filter for HistoriqueScolaireViewSet."""

    class Meta:
        model = HistoriqueScolaire
        fields = {
            'eleve': ['exact'],
            'classe': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
            'decision': ['exact'],
            'moyenne_generale': ['gte', 'lte'],
            'rang': ['exact', 'gte', 'lte'],
        }


class HistoriqueScolaireViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student academic history."""

    queryset = HistoriqueScolaire.objects.select_related('eleve', 'classe').all()
    serializer_class = HistoriqueScolaireSerializer
    filterset_class = HistoriqueScolaireFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    ]
    ordering_fields = ['annee_scolaire', 'moyenne_generale', 'rang', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]
