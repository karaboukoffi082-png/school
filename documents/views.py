"""Views for the documents app."""

import django_filters
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import TypeDocument, Document
from .serializers import (
    TypeDocumentSerializer,
    DocumentSerializer,
    DocumentCreateSerializer,
)
from accounts.permissions import IsRole


class TypeDocumentViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing document types."""

    queryset = TypeDocument.objects.all()
    serializer_class = TypeDocumentSerializer
    search_fields = ['nom']
    ordering_fields = ['nom']


class DocumentFilter(django_filters.FilterSet):
    """Filter for DocumentViewSet."""

    date_after = django_filters.DateTimeFilter(
        field_name='date_creation', lookup_expr='gte',
    )
    date_before = django_filters.DateTimeFilter(
        field_name='date_creation', lookup_expr='lte',
    )
    valide = django_filters.BooleanFilter(
        method='filter_valide',
    )

    class Meta:
        model = Document
        fields = {
            'eleve': ['exact'],
            'type': ['exact'],
            'cree_par': ['exact'],
        }

    def filter_valide(self, queryset, name, value):
        from django.utils import timezone
        today = timezone.now().date()
        if value:
            return queryset.filter(
                valide_jusqua__isnull=True,
            ) | queryset.filter(valide_jusqua__gte=today)
        return queryset.filter(
            valide_jusqua__isnull=False,
            valide_jusqua__lt=today,
        )


class DocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing documents."""

    queryset = Document.objects.select_related('eleve', 'type', 'cree_par').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return DocumentCreateSerializer
        return DocumentSerializer

    filterset_class = DocumentFilter
    search_fields = [
        'titre', 'eleve__first_name', 'eleve__last_name',
        'eleve__matricule',
    ]
    ordering_fields = ['date_creation', 'titre', 'eleve']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=[
                    'super_admin', 'directeur', 'secretaire',
                ]),
            ]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        """Auto-set the creator to the current user."""
        serializer.save(cree_par=self.request.user)
