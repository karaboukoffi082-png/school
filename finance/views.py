"""Views for the finance app."""

import django_filters
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Count

from .models import TypeFrais, Frais, Paiement, RappelPaiement
from .serializers import (
    TypeFraisSerializer,
    FraisSerializer,
    FraisCreateSerializer,
    PaiementSerializer,
    PaiementCreateSerializer,
    RappelPaiementSerializer,
    RappelPaiementCreateSerializer,
)
from accounts.permissions import IsRole


class TypeFraisViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing fee types."""

    queryset = TypeFrais.objects.all()
    serializer_class = TypeFraisSerializer
    search_fields = ['nom']
    ordering_fields = ['nom']


class FraisFilter(django_filters.FilterSet):
    """Filter for FraisViewSet."""

    montant_min = django_filters.NumberFilter(field_name='montant', lookup_expr='gte')
    montant_max = django_filters.NumberFilter(field_name='montant', lookup_expr='lte')

    class Meta:
        model = Frais
        fields = {
            'type': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
            'montant': ['exact', 'gte', 'lte'],
        }


class FraisViewSet(viewsets.ModelViewSet):
    """ViewSet for managing school fees."""

    queryset = Frais.objects.select_related('type').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return FraisCreateSerializer
        return FraisSerializer

    filterset_class = FraisFilter
    search_fields = ['description', 'type__nom']
    ordering_fields = ['type', 'montant', 'annee_scolaire', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'comptable']),
            ]
        return [IsAuthenticated()]


class PaiementFilter(django_filters.FilterSet):
    """Filter for PaiementViewSet."""

    date_after = django_filters.DateFilter(field_name='date_paiement', lookup_expr='gte')
    date_before = django_filters.DateFilter(field_name='date_paiement', lookup_expr='lte')
    montant_min = django_filters.NumberFilter(field_name='montant_paye', lookup_expr='gte')
    montant_max = django_filters.NumberFilter(field_name='montant_paye', lookup_expr='lte')

    class Meta:
        model = Paiement
        fields = {
            'eleve': ['exact'],
            'frais': ['exact'],
            'mode': ['exact'],
            'statut': ['exact'],
            'caissier': ['exact'],
            'date_paiement': ['exact', 'gte', 'lte', 'range'],
            'montant_paye': ['exact', 'gte', 'lte'],
        }


class PaiementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing payments."""

    queryset = Paiement.objects.select_related('eleve', 'frais', 'frais__type', 'caissier').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PaiementCreateSerializer
        return PaiementSerializer

    filterset_class = PaiementFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
        'recu_numero', 'reference',
    ]
    ordering_fields = [
        'date_paiement', 'montant_paye', 'statut', 'recu_numero',
    ]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'comptable']),
            ]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='stats')
    def payment_stats(self, request):
        """Get payment statistics."""
        from django.db.models import Q

        stats = Paiement.objects.aggregate(
            total_paye=Sum('montant_paye'),
            total_paiements=Count('id'),
            paiement_complet=Count('id', filter=Q(statut='complet')),
            paiement_partiel=Count('id', filter=Q(statut='partiel')),
            paiement_impaye=Count('id', filter=Q(statut='impaye')),
        )
        return Response(stats)

    @action(detail=True, methods=['post'], url_path='mark-complete')
    def mark_complete(self, request, pk=None):
        """Mark a payment as complete."""
        paiement = self.get_object()
        paiement.statut = 'complet'
        paiement.save()
        return Response({
            'message': 'Paiement marqué comme complet.',
            'paiement': PaiementSerializer(paiement).data,
        })


class RappelPaiementFilter(django_filters.FilterSet):
    """Filter for RappelPaiementViewSet."""

    date_after = django_filters.DateTimeFilter(
        field_name='date_rappel', lookup_expr='gte',
    )
    date_before = django_filters.DateTimeFilter(
        field_name='date_rappel', lookup_expr='lte',
    )

    class Meta:
        model = RappelPaiement
        fields = {
            'eleve': ['exact'],
            'frais': ['exact'],
            'canal': ['exact'],
            'envoye': ['exact'],
        }


class RappelPaiementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing payment reminders."""

    queryset = RappelPaiement.objects.select_related('eleve', 'frais', 'frais__type').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return RappelPaiementCreateSerializer
        return RappelPaiementSerializer

    filterset_class = RappelPaiementFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
        'message',
    ]
    ordering_fields = ['date_rappel', 'envoye']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'comptable']),
            ]
        return [IsAuthenticated()]
