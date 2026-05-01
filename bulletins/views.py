"""Views for the bulletins app."""

import django_filters
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg, Sum, Min, Max, Count, Q
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.conf import settings
from django.core.files.storage import default_storage

from .models import TypeBulletin, Bulletin, DetailBulletin, BulletinTemplate
from school_classes.models import Etablissement, Classe
from subjects.models import Matiere, Affectation
from accounts.models import CustomUser
from .serializers import (
    TypeBulletinSerializer,
    BulletinSerializer,
    BulletinCreateSerializer,
    BulletinDetailFullSerializer,
    DetailBulletinSerializer,
    DetailBulletinCreateSerializer,
    BulletinTemplateSerializer,
    BulletinTemplateCreateSerializer,
    EtablissementSerializer,
)
from accounts.permissions import IsRole


class TypeBulletinViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing bulletin types."""

    queryset = TypeBulletin.objects.all()
    serializer_class = TypeBulletinSerializer
    search_fields = ['nom']
    ordering_fields = ['nom']


class BulletinTemplateFilter(django_filters.FilterSet):
    """Filter for BulletinTemplateViewSet."""

    class Meta:
        model = BulletinTemplate
        fields = {
            'style': ['exact'],
            'est_defaut': ['exact'],
            'created_by': ['exact'],
        }


class BulletinTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for managing bulletin templates."""

    queryset = BulletinTemplate.objects.all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return BulletinTemplateCreateSerializer
        return BulletinTemplateSerializer

    filterset_class = BulletinTemplateFilter
    search_fields = ['nom', 'description']
    ordering_fields = ['nom', 'style', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur']),
            ]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='default')
    def get_default(self, request):
        """Get the default template."""
        template = BulletinTemplate.objects.filter(est_defaut=True).first()
        if not template:
            # Create a default template if none exists
            template = BulletinTemplate.objects.create(
                nom='Classique Bleu',
                style='classique',
                est_defaut=True,
            )
        serializer = BulletinTemplateSerializer(template)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], url_path='preview-colors')
    def preview_colors(self, request):
        """Preview a template with custom colors without saving."""
        data = request.data
        return Response({
            'entete_bg': data.get('entete_bg_color', '#1e3a8a'),
            'entete_text': data.get('entete_text_color', '#ffffff'),
            'accent': data.get('accent_color', '#2563eb'),
            'table_header_bg': data.get('table_header_bg', '#dbeafe'),
            'table_header_text': data.get('table_header_text', '#1e3a8a'),
            'table_border': data.get('table_border_color', '#93c5fd'),
            'alt_row': data.get('alt_row_color', '#f0f9ff'),
            'footer_bg': data.get('footer_bg_color', '#1e3a8a'),
            'footer_text': data.get('footer_text_color', '#ffffff'),
        })


class BulletinFilter(django_filters.FilterSet):
    """Filter for BulletinViewSet."""

    class Meta:
        model = Bulletin
        fields = {
            'eleve': ['exact'],
            'classe': ['exact'],
            'type': ['exact'],
            'annee_scolaire': ['exact', 'icontains'],
            'periode': ['exact', 'icontains'],
            'signature_direction': ['exact'],
            'template': ['exact'],
        }


class BulletinViewSet(viewsets.ModelViewSet):
    """ViewSet for managing bulletins."""

    queryset = Bulletin.objects.select_related(
        'eleve', 'classe', 'type', 'template',
    ).all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return BulletinDetailFullSerializer
        if self.action in ['create', 'update', 'partial_update']:
            return BulletinCreateSerializer
        return BulletinSerializer

    filterset_class = BulletinFilter
    search_fields = [
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    ]
    ordering_fields = [
        'annee_scolaire', 'date_emission', 'moyenne_generale', 'rang',
    ]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur', 'censeur']),
            ]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], url_path='generate')
    def generate_bulletin(self, request):
        """
        Generate or regenerate a bulletin for a student.
        Computes moyenne_generale from detail bulletins.
        """
        eleve_id = request.data.get('eleve')
        classe_id = request.data.get('classe')
        type_id = request.data.get('type')
        periode = request.data.get('periode')
        annee_scolaire = request.data.get('annee_scolaire')

        if not all([eleve_id, classe_id, type_id, periode, annee_scolaire]):
            return Response(
                {'error': 'eleve, classe, type, periode et annee_scolaire sont requis.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        bulletin_data = request.data.get('bulletin_data', {})
        if 'effectif_classe' not in bulletin_data:
            try:
                classe = Classe.objects.get(pk=classe_id)
                bulletin_data['effectif_classe'] = classe.inscriptions.filter(
                    statut='actif', annee_scolaire=annee_scolaire
                ).count()
            except Classe.DoesNotExist:
                pass

        bulletin, created = Bulletin.objects.update_or_create(
            eleve_id=eleve_id,
            classe_id=classe_id,
            type_id=type_id,
            periode=periode,
            annee_scolaire=annee_scolaire,
            defaults=bulletin_data,
        )

        # Recompute moyenne
        details = bulletin.details.all()
        if details.exists():
            total_coeff = details.aggregate(total=Sum('coefficient'))['total'] or 0
            total_notes = sum(
                (d.note or 0) * d.coefficient for d in details
            )
            bulletin.moyenne_generale = round(total_notes / total_coeff, 2) if total_coeff > 0 else None
            bulletin.save()

        return Response(
            {
                'message': 'Bulletin généré avec succès.' if created else 'Bulletin mis à jour.',
                'bulletin': BulletinDetailFullSerializer(bulletin).data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @action(detail=False, methods=['post'], url_path='generate-batch')
    def generate_batch(self, request):
        """Generate bulletins for all students in a class."""
        classe_id = request.data.get('classe')
        type_id = request.data.get('type')
        periode = request.data.get('periode')
        annee_scolaire = request.data.get('annee_scolaire')
        template_id = request.data.get('template')

        if not all([classe_id, type_id, periode, annee_scolaire]):
            return Response(
                {'error': 'classe, type, periode et annee_scolaire sont requis.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from school_classes.models import Inscription
        inscriptions = Inscription.objects.filter(
            classe_id=classe_id, annee_scolaire=annee_scolaire, statut='actif',
        )
        effectif = inscriptions.count()
        created_count = 0

        for inscription in inscriptions:
            bulletin_data = request.data.get('bulletin_data', {})
            bulletin_data['effectif_classe'] = effectif
            if template_id:
                bulletin_data['template_id'] = template_id

            bulletin, created = Bulletin.objects.update_or_create(
                eleve_id=inscription.eleve_id,
                classe_id=classe_id,
                type_id=type_id,
                periode=periode,
                annee_scolaire=annee_scolaire,
                defaults=bulletin_data,
            )
            if created:
                created_count += 1

        return Response({
            'message': f'{created_count} bulletins créés, {effectif - created_count} mis à jour.',
            'total': effectif,
            'created': created_count,
        })

    @action(detail=True, methods=['post'], url_path='sign')
    def sign_bulletin(self, request, pk=None):
        """Sign a bulletin (mark as signed by direction)."""
        bulletin = self.get_object()
        bulletin.signature_direction = True
        bulletin.save()
        return Response({
            'message': 'Bulletin signé avec succès.',
            'bulletin': BulletinSerializer(bulletin).data,
        })

    @action(detail=True, methods=['get'], url_path='pdf')
    def generate_pdf(self, request, pk=None):
        """Generate a PDF for the bulletin."""
        bulletin = self.get_object()
        etablissement = Etablissement.objects.first()

        # Get template colors
        template_colors = {}
        if bulletin.template:
            template_colors = {
                'entete_bg': bulletin.template.entete_bg_color,
                'entete_text': bulletin.template.entete_text_color,
                'accent': bulletin.template.accent_color,
                'table_header_bg': bulletin.template.table_header_bg,
                'table_header_text': bulletin.template.table_header_text,
                'table_border': bulletin.template.table_border_color,
                'alt_row': bulletin.template.alt_row_color,
                'footer_bg': bulletin.template.footer_bg_color,
                'footer_text': bulletin.template.footer_text_color,
                'show_logo': bulletin.template.show_logo,
                'show_moyenne_classe': bulletin.template.show_moyenne_classe,
                'show_appreciation': bulletin.template.show_appreciation,
                'show_conseil_classe': bulletin.template.show_conseil_classe,
                'show_signature': bulletin.template.show_signature,
                'show_rang': bulletin.template.show_rang,
                'font_size': bulletin.template.font_size,
                'orientation': bulletin.template.orientation,
            }

        # Get etablissement info
        etab_info = {}
        if etablissement:
            etab_info = {
                'nom': etablissement.nom,
                'slogan': etablissement.slogan,
                'adresse': etablissement.adresse,
                'telephone': etablissement.telephone,
                'email': etablissement.email,
                'ville': etablissement.ville,
                'pays': etablissement.pays,
                'bp': etablissement.bp,
                'ifu': etablissement.ifu,
                'rccm': etablissement.rccm,
                'directeur_nom': etablissement.directeur_nom,
                'censeur_nom': etablissement.censeur_nom,
                'logo_url': etablissement.logo.url if etablissement.logo else None,
            }

        # Build context for PDF template
        context = {
            'bulletin': bulletin,
            'details': bulletin.details.select_related('matiere', 'enseignant', 'type_evaluation').all(),
            'etablissement': etab_info,
            'template': template_colors,
        }

        html_string = render_to_string('bulletins/bulletin_pdf.html', context)

        try:
            from weasyprint import HTML
            html = HTML(string=html_string)
            pdf = html.write_pdf()

            response = HttpResponse(pdf, content_type='application/pdf')
            response['Content-Disposition'] = f'inline; filename="bulletin_{bulletin.eleve.matricule}_{bulletin.periode.replace(" ", "_")}.pdf"'
            return response
        except Exception as e:
            return Response(
                {'error': f'Erreur de génération PDF: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class DetailBulletinFilter(django_filters.FilterSet):
    """Filter for DetailBulletinViewSet."""

    class Meta:
        model = DetailBulletin
        fields = {
            'bulletin': ['exact'],
            'matiere': ['exact'],
            'coefficient': ['exact', 'gte', 'lte'],
            'type_evaluation': ['exact'],
        }


class DetailBulletinViewSet(viewsets.ModelViewSet):
    """ViewSet for managing bulletin details."""

    queryset = DetailBulletin.objects.select_related(
        'bulletin', 'matiere', 'enseignant', 'type_evaluation',
    ).all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return DetailBulletinCreateSerializer
        return DetailBulletinSerializer

    filterset_class = DetailBulletinFilter
    search_fields = ['matiere__nom', 'matiere__code', 'appreciation']
    ordering_fields = ['matiere', 'coefficient', 'note']


class EtablissementViewSet(viewsets.ModelViewSet):
    """ViewSet for managing school settings."""

    queryset = Etablissement.objects.all()
    serializer_class = EtablissementSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsRole(allowed_roles=['super_admin', 'directeur'])]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='current')
    def get_current(self, request):
        """Get current school settings (singleton pattern)."""
        etab = Etablissement.objects.first()
        if not etab:
            return Response({'detail': 'Aucun établissement configuré.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = EtablissementSerializer(etab, context={'request': request})
        return Response(serializer.data)
