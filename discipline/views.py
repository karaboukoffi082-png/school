"""Views for the discipline app."""

import django_filters
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import TypeSanction, Sanction
from .serializers import (
    TypeSanctionSerializer,
    SanctionSerializer,
    SanctionCreateSerializer,
)
from accounts.permissions import IsRole


class TypeSanctionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing sanction types."""

    queryset = TypeSanction.objects.all()
    serializer_class = TypeSanctionSerializer
    search_fields = ['nom']
    ordering_fields = ['gravite', 'nom']


class SanctionFilter(django_filters.FilterSet):
    """Filter for SanctionViewSet."""

    date_after = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = Sanction
        fields = {
            'eleve': ['exact'],
            'type': ['exact'],
            'enseignant': ['exact'],
            'gravite': ['exact', 'gte', 'lte'],
            'date': ['exact', 'gte', 'lte', 'range'],
            'parent_convoc': ['exact'],
        }


class SanctionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing disciplinary sanctions."""

    queryset = Sanction.objects.select_related('eleve', 'type', 'enseignant').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return SanctionCreateSerializer
        return SanctionSerializer

    filterset_class = SanctionFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
        'motif', 'description',
    ]
    ordering_fields = ['date', 'gravite', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'censeur', 'surveillant',
                ]),
            ]
        return [IsAuthenticated()]
