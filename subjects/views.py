"""Views for the subjects app."""

import django_filters
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Matiere, Affectation
from .serializers import (
    MatiereSerializer,
    MatiereListSerializer,
    AffectationSerializer,
    AffectationCreateSerializer,
)
from accounts.permissions import IsRole


class MatiereFilter(django_filters.FilterSet):
    """Filter for MatiereViewSet."""

    class Meta:
        model = Matiere
        fields = {
            'coefficient': ['exact', 'gte', 'lte'],
            'annee_scolaire': ['exact', 'icontains'],
            'code': ['exact', 'icontains'],
        }


class MatiereViewSet(viewsets.ModelViewSet):
    """ViewSet for managing subjects."""

    queryset = Matiere.objects.all()
    filterset_class = MatiereFilter
    search_fields = ['nom', 'code', 'description']
    ordering_fields = ['nom', 'code', 'coefficient', 'created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return MatiereListSerializer
        return MatiereSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]


class AffectationFilter(django_filters.FilterSet):
    """Filter for AffectationViewSet."""

    class Meta:
        model = Affectation
        fields = {
            'matiere': ['exact'],
            'enseignant': ['exact'],
            'classe': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
            'heures_hebdo': ['exact', 'gte', 'lte'],
        }


class AffectationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing teacher-subject assignments."""

    queryset = Affectation.objects.select_related(
        'matiere', 'enseignant', 'classe',
    ).all()
    filterset_class = AffectationFilter
    search_fields = [
        'matiere__nom', 'matiere__code',
        'enseignant__first_name', 'enseignant__last_name',
        'classe__nom',
    ]
    ordering_fields = ['classe', 'matiere', 'heures_hebdo', 'annee_scolaire']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return AffectationCreateSerializer
        return AffectationSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]
