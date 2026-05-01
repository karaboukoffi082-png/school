"""Views for the attendance app."""

import django_filters
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import PresenceEleve, PresenceEnseignant
from .serializers import (
    PresenceEleveSerializer,
    PresenceEleveCreateSerializer,
    PresenceEleveBatchSerializer,
    PresenceEnseignantSerializer,
    PresenceEnseignantCreateSerializer,
)
from accounts.permissions import IsRole


class PresenceEleveFilter(django_filters.FilterSet):
    """Filter for student attendance."""

    date_after = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='date', lookup_expr='lte')
    justifie = django_filters.BooleanFilter(field_name='justifie')

    class Meta:
        model = PresenceEleve
        fields = {
            'eleve': ['exact'],
            'classe': ['exact'],
            'statut': ['exact'],
            'date': ['exact', 'gte', 'lte', 'range'],
            'enseignant': ['exact'],
            'justifie': ['exact'],
        }


class PresenceEleveViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student attendance."""

    queryset = PresenceEleve.objects.select_related(
        'eleve', 'classe', 'enseignant',
    ).all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PresenceEleveCreateSerializer
        return PresenceEleveSerializer

    filterset_class = PresenceEleveFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    ]
    ordering_fields = ['date', 'classe', 'eleve', 'statut', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'censeur',
                    'surveillant', 'enseignant',
                ]),
            ]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], url_path='batch')
    def create_batch(self, request):
        """Create attendance records in batch for a class on a given date."""
        serializer = PresenceEleveBatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        classe = serializer.validated_data['classe']
        date = serializer.validated_data['date']
        enseignant = serializer.validated_data.get('enseignant')
        presences_data = serializer.validated_data['presences']

        created = []
        for presence_data in presences_data:
            pres, _ = PresenceEleve.objects.update_or_create(
                eleve_id=presence_data['eleve_id'],
                classe=classe,
                date=date,
                defaults={
                    'statut': presence_data.get('statut', 'present'),
                    'motif': presence_data.get('motif', ''),
                    'justifie': presence_data.get('justifie', False),
                    'enseignant': enseignant,
                },
            )
            created.append(PresenceEleveSerializer(pres).data)

        return Response(
            {
                'message': f'{len(created)} présences enregistrées.',
                'presences': created,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=['get'], url_path='stats/(?P<classe_id>[^/.]+)')
    def class_stats(self, request, classe_id=None):
        """Get attendance statistics for a class."""
        from django.db.models import Count, Q
        from django.utils import timezone

        queryset = self.filter_queryset(self.get_queryset())
        queryset = queryset.filter(classe_id=classe_id)

        date_after = request.query_params.get('date_after')
        date_before = request.query_params.get('date_before')
        if date_after:
            queryset = queryset.filter(date__gte=date_after)
        if date_before:
            queryset = queryset.filter(date__lte=date_before)

        stats = queryset.values('statut').annotate(count=Count('id'))
        total = queryset.count()

        return Response({
            'classe_id': classe_id,
            'total_jours': total,
            'statistiques': list(stats),
            'taux_presence': (
                round(
                    next(
                        (s['count'] for s in stats if s['statut'] == 'present'),
                        0,
                    )
                    / total * 100,
                    2,
                )
                if total > 0
                else 0
            ),
        })


class PresenceEnseignantFilter(django_filters.FilterSet):
    """Filter for teacher attendance."""

    date_after = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = PresenceEnseignant
        fields = {
            'enseignant': ['exact'],
            'classe': ['exact'],
            'matiere': ['exact'],
            'statut': ['exact'],
            'date': ['exact', 'gte', 'lte', 'range'],
        }


class PresenceEnseignantViewSet(viewsets.ModelViewSet):
    """ViewSet for managing teacher attendance."""

    queryset = PresenceEnseignant.objects.select_related(
        'enseignant', 'matiere', 'classe', 'remplacant',
    ).all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PresenceEnseignantCreateSerializer
        return PresenceEnseignantSerializer

    filterset_class = PresenceEnseignantFilter
    search_fields = [
        'enseignant__first_name', 'enseignant__last_name',
        'matiere__nom', 'classe__nom',
    ]
    ordering_fields = ['date', 'classe', 'enseignant', 'statut', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'censeur', 'surveillant',
                ]),
            ]
        return [IsAuthenticated()]
