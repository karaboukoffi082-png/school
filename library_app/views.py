"""Views for the library_app."""

import django_filters
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count

from .models import Livre, Emprunt
from .serializers import (
    LivreSerializer,
    LivreCreateSerializer,
    EmpruntSerializer,
    EmpruntCreateSerializer,
)
from accounts.permissions import IsRole


class LivreFilter(django_filters.FilterSet):
    """Filter for LivreViewSet."""

    class Meta:
        model = Livre
        fields = {
            'categorie': ['exact', 'icontains'],
            'auteur': ['exact', 'icontains'],
            'editeur': ['exact', 'icontains'],
            'annee_publication': ['exact', 'gte', 'lte'],
            'isbn': ['exact'],
        }


class LivreViewSet(viewsets.ModelViewSet):
    """ViewSet for managing library books."""

    queryset = Livre.objects.all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return LivreCreateSerializer
        return LivreSerializer

    filterset_class = LivreFilter
    search_fields = ['titre', 'auteur', 'isbn', 'categorie', 'editeur']
    ordering_fields = ['titre', 'auteur', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'secretaire']),
            ]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='stats')
    def library_stats(self, request):
        """Get library statistics."""
        from django.db.models import Sum

        stats = Livre.objects.aggregate(
            total_livres=Count('id'),
            total_exemplaires=Sum('nombre_exemplaires'),
            total_disponibles=Sum('exemplaires_disponibles'),
        )
        emprunts_en_cours = Emprunt.objects.filter(
            statut='en_cours',
        ).count()
        emprunts_en_retard = Emprunt.objects.filter(
            statut='en_retard',
        ).count()

        return Response({
            **stats,
            'emprunts_en_cours': emprunts_en_cours,
            'emprunts_en_retard': emprunts_en_retard,
        })


class EmpruntFilter(django_filters.FilterSet):
    """Filter for EmpruntViewSet."""

    date_emprunt_after = django_filters.DateFilter(
        field_name='date_emprunt', lookup_expr='gte',
    )
    date_emprunt_before = django_filters.DateFilter(
        field_name='date_emprunt', lookup_expr='lte',
    )
    date_retour_prevue_after = django_filters.DateFilter(
        field_name='date_retour_prevue', lookup_expr='gte',
    )
    date_retour_prevue_before = django_filters.DateFilter(
        field_name='date_retour_prevue', lookup_expr='lte',
    )

    class Meta:
        model = Emprunt
        fields = {
            'livre': ['exact'],
            'eleve': ['exact'],
            'statut': ['exact'],
        }


class EmpruntViewSet(viewsets.ModelViewSet):
    """ViewSet for managing book loans."""

    queryset = Emprunt.objects.select_related('livre', 'eleve').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return EmpruntCreateSerializer
        return EmpruntSerializer

    filterset_class = EmpruntFilter
    search_fields = [
        'livre__titre', 'livre__auteur',
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    ]
    ordering_fields = ['date_emprunt', 'date_retour_prevue', 'statut']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'secretaire']),
            ]
        return [IsAuthenticated()]

    @action(detail=True, methods=['post'], url_path='return')
    def return_book(self, request, pk=None):
        """Record the return of a borrowed book."""
        from django.utils import timezone

        emprunt = self.get_object()
        if emprunt.statut == 'retourne':
            return Response(
                {'error': 'Ce livre a déjà été retourné.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        emprunt.date_retour_effective = timezone.now().date()
        emprunt.statut = 'retourne'
        emprunt.save()

        # Increment available copies
        emprunt.livre.exemplaires_disponibles += 1
        emprunt.livre.save()

        return Response({
            'message': 'Livre retourné avec succès.',
            'emprunt': EmpruntSerializer(emprunt).data,
        })
