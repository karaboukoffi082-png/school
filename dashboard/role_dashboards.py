"""Personalized dashboard data for each role."""

from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from accounts.models import CustomUser, RolePermission
from school_classes.models import Classe, Inscription
from subjects.models import Matiere
from attendance.models import PresenceEleve
from grades.models import Note, Evaluation
from bulletins.models import Bulletin
from finance.models import Paiement, Frais
from communication.models import Notification


class DashboardDataProvider:
    """Fournit les données du tableau de bord selon le rôle de l'utilisateur."""

    def __init__(self, user):
        self.user = user
        self.role = user.role
        self.today = timezone.now().date()
        self.month_start = self.today.replace(day=1)

    def get_dashboard_data(self):
        """Retourne les données appropriées selon le rôle."""
        method_name = f'get_{self.role}_data'
        method = getattr(self, method_name, self.get_default_data)
        return method()

    def get_super_admin_data(self):
        """Dashboard du super administrateur - accès à tout."""
        return {
            'role': 'super_admin',
            'titre': 'Tableau de bord Super Administrateur',
            'utilisateurs': CustomUser.objects.aggregate(
                total=Count('id'),
                eleves=Count('id', filter=Q(role='eleve')),
                enseignants=Count('id', filter=Q(role='enseignant')),
                parents=Count('id', filter=Q(role='parent')),
                administratifs=Count('id', filter=Q(role__in=[
                    'super_admin', 'directeur', 'censeur',
                    'surveillant', 'comptable', 'secretaire'
                ])),
            ),
            'classes': Classe.objects.count(),
            'matieres': Matiere.objects.count(),
            'finances': Paiement.objects.aggregate(
                total_encaisse=Sum('montant_paye'),
                paiements_complets=Count('id', filter=Q(statut='complet')),
            ),
            'permissions_panel': True,
            'can_manage_all': True,
        }

    def get_directeur_data(self):
        """Dashboard du directeur - tout sauf les notes."""
        return {
            'role': 'directeur',
            'titre': 'Tableau de bord Directeur',
            'eleves': CustomUser.objects.filter(role='eleve').count(),
            'enseignants': CustomUser.objects.filter(role='enseignant').count(),
            'classes': Classe.objects.count(),
            'inscriptions_actives': Inscription.objects.filter(statut='actif').count(),
            'finances': Paiement.objects.aggregate(
                total_encaisse=Sum('montant_paye'),
                paiements_impayes=Count('id', filter=Q(statut='impaye')),
            ),
            'bulletins_a_signer': Bulletin.objects.filter(
                signature_direction=False
            ).count(),
            'permissions': {
                'peut_voir_finances': True,
                'peut_voir_tous_eleves': True,
                'peut_modifier_notes': False,  # ⚠️ Important
                'peut_voir_tous_enseignants': True,
            },
        }

    def get_comptable_data(self):
        """Dashboard du comptable - finances UNIQUEMENT."""
        return {
            'role': 'comptable',
            'titre': 'Tableau de bord Comptabilité',
            'finances': Paiement.objects.aggregate(
                total_encaisse=Sum('montant_paye'),
                paiements_complets=Count('id', filter=Q(statut='complet')),
                paiements_partiels=Count('id', filter=Q(statut='partiel')),
                paiements_impayes=Count('id', filter=Q(statut='impaye')),
                montant_impaye=Sum(
                    'frais__montant',
                    filter=Q(statut='impaye')
                ),
            ),
            'frais_par_type': Frais.objects.values('type__nom').annotate(
                count=Count('id')
            ),
            'export_pdf_available': True,  # PDF pour les comptables
            'permissions': {
                'peut_voir_finances': True,
                'peut_modifier_finances': True,
                'peut_voir_eleves': True,  # Lecture seule
                'peut_voir_notes': False,  # Pas d'accès
                'peut_voir_matieres': False,  # Pas d'accès
            },
        }

    def get_secretaire_data(self):
        """Dashboard de la secrétaire - gestion administrative."""
        return {
            'role': 'secretaire',
            'titre': 'Tableau de bord Secrétaire',
            'eleves': CustomUser.objects.filter(role='eleve').count(),
            'enseignants': CustomUser.objects.filter(role='enseignant').count(),
            'classes': Classe.objects.count(),
            'documents_a_traiter': 5,  # À adapter
            'permissions': {
                'peut_ajouter_eleves': True,
                'peut_modifier_eleves': True,
                'peut_ajouter_classes': True,
                'peut_ajouter_enseignants': True,
                'peut_ajouter_matieres': True,  # ⚠️ À confirmer
                'peut_voir_notes': True,  # Lecture seule
                'peut_modifier_notes': False,  # Pas de modification
                'peut_voir_finances': False,  # Pas d'accès
            },
        }

    def get_enseignant_data(self):
        """Dashboard de l'enseignant - ses classes et ses notes."""
        from subjects.models import Affectation
        
        affectations = Affectation.objects.filter(enseignant=self.user)
        classes = Classe.objects.filter(
            affectation__enseignant=self.user
        ).distinct()
        
        return {
            'role': 'enseignant',
            'titre': f'Tableau de bord {self.user.get_full_name()}',
            'mes_classes': classes.count(),
            'mes_eleves': Inscription.objects.filter(
                classe__in=classes,
                statut='actif'
            ).count(),
            'evaluations_a_faire': Evaluation.objects.filter(
                classe__in=classes,
                cloturee=False
            ).count(),
            'notes_enregistrees': Note.objects.filter(
                evaluation__classe__in=classes
            ).count(),
            'permissions': {
                'peut_voir_ses_classes': True,
                'peut_voir_ses_eleves': True,
                'peut_ajouter_notes': True,
                'peut_modifier_notes': True,
                'peut_voir_finances': False,
                'peut_voir_autres_enseignants': False,
            },
        }

    def get_eleve_data(self):
        """Dashboard de l'élève - ses données personnelles UNIQUEMENT."""
        from school_classes.models import Inscription
        
        inscription = Inscription.objects.filter(
            eleve=self.user,
            statut='actif'
        ).first()
        
        if inscription:
            classe = inscription.classe
            notes = Note.objects.filter(
                eleve=self.user
            )
            presences = PresenceEleve.objects.filter(
                eleve=self.user,
                date__gte=self.month_start
            )
        else:
            classe = None
            notes = Note.objects.none()
            presences = PresenceEleve.objects.none()

        return {
            'role': 'eleve',
            'titre': 'Mon Tableau de Bord',
            'ma_classe': str(classe) if classe else 'Non inscrit',
            'mes_notes': notes.count(),
            'moyenne': notes.aggregate(moy=Avg('valeur'))['moy'],
            'presences_ce_mois': presences.filter(statut='present').count(),
            'absences_ce_mois': presences.filter(statut='absent').count(),
            'mes_bulletins': Bulletin.objects.filter(eleve=self.user).count(),
            'mes_messages': Notification.objects.filter(
                destinataire=self.user,
                lu=False
            ).count(),
            'permissions': {
                'peut_voir_ses_notes': True,
                'peut_voir_ses_presences': True,
                'peut_voir_ses_bulletins': True,
                'peut_voir_autres_eleves': False,
                'peut_voir_finances': False,
                'peut_voir_enseignants': False,
                'peut_voir_toutes_infos_ecole': False,
            },
        }

    def get_parent_data(self):
        """Dashboard du parent - données de ses enfants UNIQUEMENT."""
        from accounts.models import ParentProfile
        
        parent_profiles = ParentProfile.objects.filter(parent=self.user)
        enfants = [p.eleve for p in parent_profiles]
        
        enfants_data = []
        for enfant in enfants:
            inscription = Inscription.objects.filter(
                eleve=enfant,
                statut='actif'
            ).first()
            if inscription:
                enfants_data.append({
                    'nom': enfant.get_full_name(),
                    'classe': str(inscription.classe),
                    'moyenne': Note.objects.filter(
                        eleve=enfant
                    ).aggregate(moy=Avg('valeur'))['moy'],
                })

        return {
            'role': 'parent',
            'titre': 'Suivi de mes Enfants',
            'nombre_enfants': len(enfants),
            'enfants': enfants_data,
            'permissions': {
                'peut_voir_enfants': True,
                'peut_voir_notes_enfants': True,
                'peut_voir_autres_eleves': False,
                'peut_voir_tous_enseignants': False,
                'peut_voir_finances_autres': False,
            },
        }

    def get_default_data(self):
        """Données par défaut minimalistes."""
        return {
            'role': self.role,
            'titre': 'Tableau de bord',
            'permissions': RolePermission.get_user_permissions(self.user),
        }
