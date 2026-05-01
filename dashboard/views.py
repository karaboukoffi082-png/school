"""Views for the dashboard app — aggregated statistics."""

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone


from accounts.models import CustomUser
from school_classes.models import Classe, Inscription
from subjects.models import Matiere, Affectation
from students.models import DossierScolaire
from attendance.models import PresenceEleve, PresenceEnseignant
from grades.models import Evaluation, Note
from exams.models import Examen
from bulletins.models import Bulletin
from finance.models import Paiement, Frais
from library_app.models import Livre, Emprunt
from discipline.models import Sanction
from communication.models import Notification
from documents.models import Document
from activities.models import Activite, Participation


class DashboardStatsView(APIView):
    """
    API view that returns aggregated statistics for the dashboard.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        data = {}

        # ── User statistics ─────────────────────────────────────────
        data['utilisateurs'] = CustomUser.objects.aggregate(
            total=Count('id'),
            eleves=Count('id', filter=Q(role='eleve')),
            enseignants=Count('id', filter=Q(role='enseignant')),
            parents=Count('id', filter=Q(role='parent')),
            administratifs=Count('id', filter=Q(role__in=[
                'super_admin', 'directeur', 'censeur',
                'surveillant', 'comptable', 'secretaire',
            ])),
        )

        # ── Class statistics ────────────────────────────────────────
        data['classes'] = {
            'total': Classe.objects.count(),
            'inscriptions_actives': Inscription.objects.filter(
                statut='actif',
            ).count(),
        }

        # ── Subject statistics ──────────────────────────────────────
        data['matieres'] = Matiere.objects.count()
        data['affectations'] = Affectation.objects.count()

        # ── Student records ─────────────────────────────────────────
        data['dossiers'] = DossierScolaire.objects.count()

        # ── Attendance (current month) ──────────────────────────────
        today = timezone.now().date()
        first_of_month = today.replace(day=1)

        data['presences_eleves'] = PresenceEleve.objects.filter(
            date__gte=first_of_month,
        ).aggregate(
            presents=Count('id', filter=Q(statut='present')),
            absents=Count('id', filter=Q(statut='absent')),
            retards=Count('id', filter=Q(statut='retard')),
        )

        data['presences_enseignants'] = PresenceEnseignant.objects.filter(
            date__gte=first_of_month,
        ).aggregate(
            presents=Count('id', filter=Q(statut='present')),
            absents=Count('id', filter=Q(statut='absent')),
            retards=Count('id', filter=Q(statut='retard')),
        )

        # ── Grades ──────────────────────────────────────────────────
        data['evaluations'] = {
            'total': Evaluation.objects.count(),
            'notes_enregistrees': Note.objects.count(),
            'moyenne_generale': Note.objects.aggregate(
                moy=Avg('valeur'),
            )['moy'],
        }

        # ── Exams ───────────────────────────────────────────────────
        data['examens'] = Examen.objects.aggregate(
            total=Count('id'),
            planifies=Count('id', filter=Q(statut='planifie')),
            en_cours=Count('id', filter=Q(statut='en_cours')),
            termines=Count('id', filter=Q(statut='termine')),
        )

        # ── Bulletins ──────────────────────────────────────────────
        data['bulletins'] = {
            'total': Bulletin.objects.count(),
            'signes': Bulletin.objects.filter(
                signature_direction=True,
            ).count(),
        }

        # ── Finance ─────────────────────────────────────────────────
        data['finances'] = Paiement.objects.aggregate(
            total_encaisse=Sum('montant_paye'),
            paiements_complets=Count('id', filter=Q(statut='complet')),
            paiements_partiels=Count('id', filter=Q(statut='partiel')),
            paiements_impayes=Count('id', filter=Q(statut='impaye')),
        )

        # ── Library ─────────────────────────────────────────────────
        data['bibliotheque'] = {
            'total_livres': Livre.objects.count(),
            'exemplaires_disponibles': Livre.objects.aggregate(
                total=Sum('exemplaires_disponibles'),
            )['total'] or 0,
            'emprunts_en_cours': Emprunt.objects.filter(
                statut='en_cours',
            ).count(),
            'emprunts_en_retard': Emprunt.objects.filter(
                statut='en_retard',
            ).count(),
        }

        # ── Discipline ──────────────────────────────────────────────
        data['discipline'] = {
            'total_sanctions': Sanction.objects.count(),
            'sanctions_ce_mois': Sanction.objects.filter(
                date__gte=first_of_month,
            ).count(),
        }

        # ── Notifications (for current user) ────────────────────────
        data['mes_notifications'] = {
            'non_lues': user.notifications.filter(lu=False).count(),
            'total': user.notifications.count(),
        }

        # ── Documents ───────────────────────────────────────────────
        data['documents'] = Document.objects.count()

        # ── Activities ──────────────────────────────────────────────
        data['activites'] = Activite.objects.count()
        data['participations'] = Participation.objects.count()

        return Response(data)
