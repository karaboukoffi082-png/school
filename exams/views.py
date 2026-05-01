"""Views for the exams app."""

import django_filters
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Examen, PlanExamen, Deliberation, PVExamen
from .serializers import (
    ExamenSerializer,
    PlanExamenSerializer,
    PlanExamenCreateSerializer,
    DeliberationSerializer,
    DeliberationCreateSerializer,
    PVExamenSerializer,
)
from accounts.permissions import IsRole


class ExamenFilter(django_filters.FilterSet):
    """Filter for ExamenViewSet."""

    date_debut_after = django_filters.DateFilter(
        field_name='date_debut', lookup_expr='gte',
    )
    date_debut_before = django_filters.DateFilter(
        field_name='date_debut', lookup_expr='lte',
    )

    class Meta:
        model = Examen
        fields = {
            'type': ['exact', 'icontains'],
            'statut': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
        }


class ExamenViewSet(viewsets.ModelViewSet):
    """ViewSet for managing exams."""

    queryset = Examen.objects.all()
    serializer_class = ExamenSerializer
    filterset_class = ExamenFilter
    search_fields = ['titre', 'type']
    ordering_fields = ['date_debut', 'date_fin', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]


class PlanExamenFilter(django_filters.FilterSet):
    """Filter for PlanExamenViewSet."""

    date_after = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = PlanExamen
        fields = {
            'examen': ['exact'],
            'matiere': ['exact'],
            'classe': ['exact'],
            'date': ['exact', 'gte', 'lte', 'range'],
            'salle': ['exact', 'icontains'],
        }


class PlanExamenViewSet(viewsets.ModelViewSet):
    """ViewSet for managing exam schedules."""

    queryset = PlanExamen.objects.select_related(
        'examen', 'matiere', 'classe',
    ).all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PlanExamenCreateSerializer
        return PlanExamenSerializer

    filterset_class = PlanExamenFilter
    search_fields = ['matiere__nom', 'classe__nom', 'salle']
    ordering_fields = ['date', 'heure_debut', 'duree']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]


class DeliberationFilter(django_filters.FilterSet):
    """Filter for DeliberationViewSet."""

    class Meta:
        model = Deliberation
        fields = {
            'examen': ['exact'],
            'classe': ['exact'],
            'date': ['exact', 'gte', 'lte'],
        }


class DeliberationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing deliberations."""

    queryset = Deliberation.objects.select_related('examen', 'classe').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return DeliberationCreateSerializer
        return DeliberationSerializer

    filterset_class = DeliberationFilter
    search_fields = ['examen__titre', 'classe__nom', 'jury', 'observations']
    ordering_fields = ['date', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]


class PVExamenViewSet(viewsets.ModelViewSet):
    """ViewSet for managing exam report cards (PV)."""

    queryset = PVExamen.objects.select_related('deliberation', 'deliberation__examen', 'deliberation__classe').all()
    serializer_class = PVExamenSerializer
    search_fields = ['deliberation__examen__titre', 'deliberation__classe__nom']
    ordering_fields = ['date_generation']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]

    @action(detail=True, methods=['get'], url_path='content')
    def get_content(self, request, pk=None):
        """Get the full content of a PV."""
        pv = self.get_object()
        return Response({
            'id': pv.id,
            'contenu': pv.contenu,
            'date_generation': pv.date_generation,
            'deliberation': {
                'examen': pv.deliberation.examen.titre,
                'classe': str(pv.deliberation.classe),
                'date': pv.deliberation.date,
                'decisions': pv.deliberation.decisions,
            },
        })
