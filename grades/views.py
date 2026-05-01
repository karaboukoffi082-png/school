"""Views for the grades app."""

import django_filters
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg, Min, Max, Count

from .models import TypeEvaluation, Evaluation, Note
from .serializers import (
    TypeEvaluationSerializer,
    EvaluationSerializer,
    EvaluationListSerializer,
    EvaluationCreateSerializer,
    NoteSerializer,
    NoteCreateSerializer,
    NoteBulkCreateSerializer,
)
from accounts.permissions import IsRole


class TypeEvaluationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing evaluation types."""

    queryset = TypeEvaluation.objects.all()
    serializer_class = TypeEvaluationSerializer
    search_fields = ['nom']
    ordering_fields = ['nom']


class EvaluationFilter(django_filters.FilterSet):
    """Filter for EvaluationViewSet."""

    date_after = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='date', lookup_expr='lte')

    class Meta:
        model = Evaluation
        fields = {
            'matiere': ['exact'],
            'classe': ['exact'],
            'enseignant': ['exact'],
            'type': ['exact'],
            'trimestre': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
            'date': ['exact', 'gte', 'lte', 'range'],
        }


class EvaluationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing evaluations."""

    queryset = Evaluation.objects.select_related(
        'matiere', 'classe', 'enseignant', 'type',
    ).all()

    def get_serializer_class(self):
        if self.action == 'list':
            return EvaluationListSerializer
        if self.action in ['create', 'update', 'partial_update']:
            return EvaluationCreateSerializer
        return EvaluationSerializer

    filterset_class = EvaluationFilter
    search_fields = ['titre', 'matiere__nom', 'classe__nom']
    ordering_fields = ['date', 'titre', 'trimestre', 'matiere', 'classe']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'censeur', 'enseignant',
                ]),
            ]
        return [IsAuthenticated()]


class NoteFilter(django_filters.FilterSet):
    """Filter for NoteViewSet."""

    valeur_min = django_filters.NumberFilter(field_name='valeur', lookup_expr='gte')
    valeur_max = django_filters.NumberFilter(field_name='valeur', lookup_expr='lte')

    class Meta:
        model = Note
        fields = {
            'evaluation': ['exact'],
            'eleve': ['exact'],
            'valeur': ['exact', 'gte', 'lte', 'range'],
        }


class NoteViewSet(viewsets.ModelViewSet):
    """ViewSet for managing student grades."""

    queryset = Note.objects.select_related('evaluation', 'eleve', 'evaluation__matiere').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return NoteCreateSerializer
        return NoteSerializer

    filterset_class = NoteFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    ]
    ordering_fields = ['valeur', 'evaluation', 'eleve', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'censeur', 'enseignant',
                ]),
            ]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], url_path='bulk')
    def bulk_create(self, request):
        """Create multiple notes for an evaluation at once."""
        serializer = NoteBulkCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        evaluation = serializer.validated_data['evaluation']
        notes_data = serializer.validated_data['notes']

        created = []
        for note_data in notes_data:
            note, _ = Note.objects.update_or_create(
                evaluation=evaluation,
                eleve_id=note_data['eleve_id'],
                defaults={
                    'valeur': note_data['valeur'],
                    'appreciation': note_data.get('appreciation', ''),
                },
            )
            created.append(NoteSerializer(note).data)

        return Response(
            {
                'message': f'{len(created)} notes enregistrées.',
                'notes': created,
            },
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=False,
        methods=['get'],
        url_path='stats/(?P<evaluation_id>[^/.]+)',
    )
    def evaluation_stats(self, request, evaluation_id=None):
        """Get statistics for a specific evaluation."""
        from .serializers import ClasseMoyenneSerializer

        notes = Note.objects.filter(evaluation_id=evaluation_id)
        stats = notes.aggregate(
            moyenne=Avg('valeur'),
            note_min=Min('valeur'),
            note_max=Max('valeur'),
            count=Count('id'),
        )

        return Response({
            'evaluation_id': evaluation_id,
            'moyenne': stats['moyenne'],
            'note_min': stats['note_min'],
            'note_max': stats['note_max'],
            'nombre_notes': stats['count'],
        })
