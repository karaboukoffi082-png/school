"""Views for the activities app."""

import django_filters
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import TypeActivite, Activite, Participation
from .serializers import (
    TypeActiviteSerializer,
    ActiviteSerializer,
    ActiviteCreateSerializer,
    ParticipationSerializer,
    ParticipationCreateSerializer,
)
from accounts.permissions import IsRole


class TypeActiviteViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing activity types."""

    queryset = TypeActivite.objects.all()
    serializer_class = TypeActiviteSerializer
    search_fields = ['nom']
    ordering_fields = ['nom']


class ActiviteFilter(django_filters.FilterSet):
    """Filter for ActiviteViewSet."""

    date_debut_after = django_filters.DateFilter(field_name='date_debut', lookup_expr='gte')
    date_debut_before = django_filters.DateFilter(field_name='date_debut', lookup_expr='lte')

    class Meta:
        model = Activite
        fields = {
            'type': ['exact'],
            'organisateur': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
        }


class ActiviteViewSet(viewsets.ModelViewSet):
    """ViewSet for managing extracurricular activities."""

    queryset = Activite.objects.select_related('type', 'organisateur').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ActiviteCreateSerializer
        return ActiviteSerializer

    filterset_class = ActiviteFilter
    search_fields = ['titre', 'description', 'lieu']
    ordering_fields = ['date_debut', 'date_fin', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'enseignant']),
            ]
        return [IsAuthenticated()]


class ParticipationFilter(django_filters.FilterSet):
    """Filter for ParticipationViewSet."""

    class Meta:
        model = Participation
        fields = {
            'activite': ['exact'],
            'eleve': ['exact'],
            'role': ['exact', 'icontains'],
        }


class ParticipationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing activity participations."""

    queryset = Participation.objects.select_related('activite', 'eleve').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ParticipationCreateSerializer
        return ParticipationSerializer

    filterset_class = ParticipationFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
        'activite__titre', 'role',
    ]
    ordering_fields = ['date_inscription', 'activite', 'eleve']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'enseignant', 'secretaire',
                ]),
            ]
        return [IsAuthenticated()]
