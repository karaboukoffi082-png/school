"""Views for the timetable app."""

import django_filters
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import CreneauHoraire, EmploiDuTemps, Evenement
from .serializers import (
    CreneauHoraireSerializer,
    EmploiDuTempsSerializer,
    EmploiDuTempsCreateSerializer,
    EvenementSerializer,
    EvenementCreateSerializer,
)
from accounts.permissions import IsRole


class CreneauHoraireFilter(django_filters.FilterSet):
    """Filter for CreneauHoraireViewSet."""

    class Meta:
        model = CreneauHoraire
        fields = {
            'jour': ['exact'],
            'ordre': ['exact', 'gte', 'lte'],
        }


class CreneauHoraireViewSet(viewsets.ModelViewSet):
    """ViewSet for managing time slots."""

    queryset = CreneauHoraire.objects.all()
    serializer_class = CreneauHoraireSerializer
    filterset_class = CreneauHoraireFilter
    search_fields = ['jour']
    ordering_fields = ['ordre', 'jour', 'heure_debut', 'heure_fin']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur']),
            ]
        return [IsAuthenticated()]


class EmploiDuTempsFilter(django_filters.FilterSet):
    """Filter for EmploiDuTempsViewSet."""

    class Meta:
        model = EmploiDuTemps
        fields = {
            'classe': ['exact'],
            'matiere': ['exact'],
            'enseignant': ['exact'],
            'creneau': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
            'salle': ['exact', 'icontains'],
        }


class EmploiDuTempsViewSet(viewsets.ModelViewSet):
    """ViewSet for managing weekly timetables."""

    queryset = EmploiDuTemps.objects.select_related(
        'classe', 'matiere', 'enseignant', 'creneau',
    ).all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return EmploiDuTempsCreateSerializer
        return EmploiDuTempsSerializer

    filterset_class = EmploiDuTempsFilter
    search_fields = [
        'classe__nom', 'matiere__nom', 'enseignant__first_name',
        'enseignant__last_name', 'salle',
    ]
    ordering_fields = ['classe', 'creneau', 'annee_scolaire']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]


class EvenementFilter(django_filters.FilterSet):
    """Filter for EvenementViewSet."""

    date_debut_after = django_filters.DateTimeFilter(
        field_name='date_debut', lookup_expr='gte',
    )
    date_debut_before = django_filters.DateTimeFilter(
        field_name='date_debut', lookup_expr='lte',
    )

    class Meta:
        model = Evenement
        fields = {
            'type': ['exact'],
            'concerne_tous': ['exact'],
            'classes_concernees': ['exact'],
        }


class EvenementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing school events."""

    queryset = Evenement.objects.prefetch_related('classes_concernees').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return EvenementCreateSerializer
        return EvenementSerializer

    filterset_class = EvenementFilter
    search_fields = ['titre', 'description']
    ordering_fields = ['date_debut', 'date_fin', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'secretaire']),
            ]
        return [IsAuthenticated()]
