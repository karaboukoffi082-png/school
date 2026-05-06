"""Views for the finance app - accounting and payments."""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
import django_filters
from django.http import HttpResponse
from datetime import datetime

from .models import Paiement, Frais, TypeFrais
from accounts.permissions import IsRole


class PaiementFilter(django_filters.FilterSet):
    """Filter for Paiement."""

    date_paiement_after = django_filters.DateFilter(
        field_name='date_paiement',
        lookup_expr='gte'
    )
    date_paiement_before = django_filters.DateFilter(
        field_name='date_paiement',
        lookup_expr='lte'
    )

    class Meta:
        model = Paiement
        fields = {
            'eleve': ['exact'],
            'frais__type': ['exact'],
            'statut': ['exact'],
            'mode': ['exact'],
        }


class PaiementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing payments (accountant only)."""

    queryset = Paiement.objects.select_related('eleve', 'frais')
    filterset_class = PaiementFilter
    search_fields = ['eleve__first_name', 'eleve__last_name', 'reference']
    ordering_fields = ['-date_paiement', 'statut']

    def get_permissions(self):
        """Only comptable and super_admin can manage payments."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['comptable', 'super_admin'])
            ]
        elif self.action in ['list', 'retrieve']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['comptable', 'super_admin', 'directeur'])
            ]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def rapport_pdf(self, request):
        """Export payments report as PDF (comptable only)."""
        if request.user.role not in ['comptable', 'super_admin']:
            return Response(
                {'error': 'Accès refusé'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Filtrer les paiements
        paiements = self.get_queryset()
        
        # Appliquer les filtres si présents
        if request.query_params.get('statut'):
            paiements = paiements.filter(statut=request.query_params.get('statut'))
        if request.query_params.get('date_after'):
            paiements = paiements.filter(
                date_paiement__gte=request.query_params.get('date_after')
            )

        # Générer PDF
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from io import BytesIO

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        # Titre
        title = Paragraph(
            "<b>RAPPORT DE PAIEMENTS</b>",
            styles['Heading1']
        )
        elements.append(title)
        elements.append(Spacer(1, 12))

        # Statistiques
        stats_text = Paragraph(
            f"""<b>Statistiques:</b><br/>
            Total encaissé: {paiements.aggregate(Sum('montant_paye'))['montant_paye__sum'] or 0} FCFA<br/>
            Paiements complets: {paiements.filter(statut='complet').count()}<br/>
            Paiements partiels: {paiements.filter(statut='partiel').count()}<br/>
            Paiements impayés: {paiements.filter(statut='impaye').count()}
            """,
            styles['Normal']
        )
        elements.append(stats_text)
        elements.append(Spacer(1, 12))

        # Tableau des paiements
        data = [['Élève', 'Frais', 'Montant', 'Statut', 'Date']]
        for p in paiements[:50]:  # Limiter à 50 lignes
            data.append([
                p.eleve.get_full_name(),
                str(p.frais.type),
                f"{p.montant_paye} FCFA",
                p.get_statut_display(),
                str(p.date_paiement)
            ])

        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(table)

        doc.build(elements)
        buffer.seek(0)

        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="rapport_paiements_{datetime.now().strftime("%Y%m%d")}.pdf"'
        return response

    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        """Get payment statistics (comptable only)."""
        if request.user.role not in ['comptable', 'super_admin', 'directeur']:
            return Response(
                {'error': 'Accès refusé'},
                status=status.HTTP_403_FORBIDDEN
            )

        stats = {
            'total_encaisse': Paiement.objects.aggregate(
                total=Sum('montant_paye')
            )['total'] or 0,
            'paiements_complets': Paiement.objects.filter(
                statut='complet'
            ).count(),
            'paiements_partiels': Paiement.objects.filter(
                statut='partiel'
            ).count(),
            'paiements_impayes': Paiement.objects.filter(
                statut='impaye'
            ).count(),
            'par_type_frais': list(
                Frais.objects.values('type__nom').annotate(
                    montant_collecte=Sum(
                        'paiements__montant_paye',
                        filter=Q(paiements__statut__in=['complet', 'partiel'])
                    )
                )
            ),
        }
        return Response(stats)
