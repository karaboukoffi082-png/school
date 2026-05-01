"""Views for the school_classes app."""

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
import django_filters

from .models import Niveau, Serie, Classe, Inscription
from .serializers import (
    NiveauSerializer,
    SerieSerializer,
    ClasseSerializer,
    ClasseListSerializer,
    InscriptionSerializer,
    InscriptionCreateSerializer,
)
from accounts.permissions import IsRole


class NiveauViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing school levels."""

    queryset = Niveau.objects.all()
    serializer_class = NiveauSerializer
    search_fields = ['nom']
    ordering_fields = ['nom', 'ordre']


class SerieViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing series."""

    queryset = Serie.objects.all()
    serializer_class = SerieSerializer
    search_fields = ['nom', 'description']
    ordering_fields = ['nom']


class ClasseFilter(django_filters.FilterSet):
    """Filter for ClasseViewSet."""

    min_capacite = django_filters.NumberFilter(field_name='capacite', lookup_expr='gte')
    max_capacite = django_filters.NumberFilter(field_name='capacite', lookup_expr='lte')
    has_prof_principal = django_filters.BooleanFilter(
        field_name='professeur_principal', lookup_expr='isnull',
        method='filter_has_prof',
    )

    class Meta:
        model = Classe
        fields = {
            'niveau': ['exact'],
            'serie': ['exact', 'isnull'],
            'annee_scolaire': ['exact', 'icontains'],
            'salle': ['exact', 'icontains'],
            'professeur_principal': ['exact'],
            'capacite': ['exact', 'gte', 'lte'],
        }

    def filter_has_prof(self, queryset, name, value):
        if value:
            return queryset.filter(professeur_principal__isnull=False)
        return queryset.filter(professeur_principal__isnull=True)


class ClasseViewSet(viewsets.ModelViewSet):
    """ViewSet for managing classes."""

    queryset = Classe.objects.select_related('niveau', 'serie', 'professeur_principal').all()
    filterset_class = ClasseFilter
    search_fields = ['nom', 'salle', 'annee_scolaire']
    ordering_fields = ['nom', 'niveau', 'capacite', 'created_at', 'annee_scolaire']

    def get_serializer_class(self):
        if self.action == 'list':
            return ClasseListSerializer
        return ClasseSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'secretaire']),
            ]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save()


class InscriptionFilter(django_filters.FilterSet):
    """Filter for InscriptionViewSet."""

    date_inscription_after = django_filters.DateFilter(
        field_name='date_inscription', lookup_expr='gte',
    )
    date_inscription_before = django_filters.DateFilter(
        field_name='date_inscription', lookup_expr='lte',
    )

    class Meta:
        model = Inscription
        fields = {
            'eleve': ['exact'],
            'classe': ['exact'],
            'statut': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
        }


class InscriptionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing enrollments."""

    queryset = Inscription.objects.select_related('eleve', 'classe').all()
    filterset_class = InscriptionFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    ]
    ordering_fields = ['date_inscription', 'annee_scolaire', 'statut']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return InscriptionCreateSerializer
        return InscriptionSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'secretaire']),
            ]
        return [IsAuthenticated()]
