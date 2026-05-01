from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from school_classes.models import Classe, Inscription, Niveau, Serie
from subjects.models import Matiere, Affectation
from students.models import DossierScolaire
from grades.models import Evaluation, Note, TypeEvaluation
from attendance.models import PresenceEleve
from finance.models import Frais, Paiement, TypeFrais
from exams.models import Examen, PlanExamen
from activities.models import Activite, TypeActivite
from communication.models import Notification, TypeNotification
from discipline.models import Sanction, TypeSanction
from library_app.models import Livre
from datetime import date, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Create test data for Smart School ERP'

    def handle(self, *args, **options):
        self._create_types()
        self._create_users()
        self._create_classes()
        self._create_students()
        self._create_matieres()
        self._create_affectations()
        self._create_evaluations()
        self._create_presences()
        self._create_finance()
        self._create_exams()
        self._create_activities()
        self._create_divers()
        self.stdout.write(self.style.SUCCESS('\n  DONNEES DE TEST CREEES AVEC SUCCES'))
        self.stdout.write('\n  Comptes de connexion :')
        self.stdout.write('  Super Admin : admin@smartschool.ci / admin123')
        self.stdout.write('  Directeur   : directeur@smartschool.ci / dir123')
        self.stdout.write('  Censeur     : censeur@smartschool.ci / cen123')
        self.stdout.write('  Enseignant  : maths@smartschool.ci / ens123')
        self.stdout.write('  Comptable   : comptable@smartschool.ci / com123')

    def _create_types(self):
        self.stdout.write('\n[0] Creation des types de reference...')
        # Niveaux
        for i, nom in enumerate(['6eme', '5eme', '4eme', '3eme', '2nde', '1ere', 'Terminale']):
            Niveau.objects.get_or_create(nom=nom, defaults={'ordre': i + 1})
        self.niveaux = {n.nom: n for n in Niveau.objects.all()}

        # Series
        for nom, desc in [('A4', 'Serie A4'), ('D', 'Serie D'), ('C', 'Serie C'), ('G2', 'Serie G2'), ('F', 'Serie F'), ('TI', 'Serie TI'), ('Sans', 'Sans serie')]:
            Serie.objects.get_or_create(nom=nom, defaults={'description': desc})
        self.series = {s.nom: s for s in Serie.objects.all()}

        # TypeEvaluation
        for t in ['interrogation', 'devoir', 'composition', 'examen_blanc', 'bac_blanc']:
            TypeEvaluation.objects.get_or_create(nom=t)
        self.type_eval_comp = TypeEvaluation.objects.get(nom='composition')

        # TypeFrais
        for nom in ['inscription', 'scolarite', 'tenue', 'cantine', 'transport', 'examen', 'autre']:
            TypeFrais.objects.get_or_create(nom=nom)

        # TypeActivite
        for t in ['sport', 'culture', 'sortie', 'club', 'concours', 'autre']:
            TypeActivite.objects.get_or_create(nom=t)

        # TypeSanction
        for t in ['avertissement', 'blame', 'mise_a_pied', 'exclusion_temporaire', 'exclusion_definitive', 'convocation_parent']:
            TypeSanction.objects.get_or_create(nom=t)

        # TypeNotification
        for t in ['absence', 'paiement', 'resultat', 'information', 'urgence']:
            TypeNotification.objects.get_or_create(nom=t)

        self.stdout.write('  OK')

    def _create_users(self):
        self.stdout.write('\n[1] Creation des utilisateurs...')
        self.users = {}
        roles = [
            ('admin', 'admin@smartschool.ci', 'Super', 'Admin', 'super_admin', 'admin123', True, 'ADM001'),
            ('directeur', 'directeur@smartschool.ci', 'M.', 'Kone Ibrahim', 'directeur', 'dir123', True, 'DIR001'),
            ('censeur', 'censeur@smartschool.ci', 'M.', 'Toure Moussa', 'censeur', 'cen123', False, 'CEN001'),
            ('surveillant', 'surveillant@smartschool.ci', 'Mme', 'Diallo Aminata', 'surveillant', 'sur123', False, 'SUR001'),
            ('comptable', 'comptable@smartschool.ci', 'M.', 'Bamba Yao', 'comptable', 'com123', False, 'COM001'),
            ('secretaire', 'secretaire@smartschool.ci', 'Mme', 'Coulibaly Mariam', 'secretaire', 'sec123', False, 'SEC001'),
        ]
        for uname, email, prenom, nom, role, pwd, is_staff, matricule in roles:
            u, created = User.objects.get_or_create(username=uname, defaults={
                'email': email, 'first_name': prenom, 'last_name': nom,
                'role': role, 'is_staff': is_staff, 'is_active': True, 'matricule': matricule,
            })
            if created:
                u.set_password(pwd)
                u.save()
            self.users[role] = u

        teachers = [
            ('ens_maths', 'maths@smartschool.ci', 'M.', 'Konan Jean', 'ENS001'),
            ('ens_francais', 'francais@smartschool.ci', 'Mme', 'NGuessan Aya', 'ENS002'),
            ('ens_svt', 'svt@smartschool.ci', 'M.', 'Yao Kofi', 'ENS003'),
            ('ens_hg', 'hg@smartschool.ci', 'M.', 'Ouattara Dramane', 'ENS004'),
            ('ens_physique', 'physique@smartschool.ci', 'M.', 'Diabate Seydou', 'ENS005'),
            ('ens_anglais', 'anglais@smartschool.ci', 'Mme', 'Koffi Akissi', 'ENS006'),
            ('ens_philo', 'philo@smartschool.ci', 'M.', 'Brou Eric', 'ENS007'),
        ]
        for uname, email, prenom, nom, matricule in teachers:
            u, created = User.objects.get_or_create(username=uname, defaults={
                'email': email, 'first_name': prenom, 'last_name': nom,
                'role': 'enseignant', 'is_active': True, 'matricule': matricule,
            })
            if created:
                u.set_password('ens123')
                u.save()
            self.users[uname] = u
        self.teacher_list = list(User.objects.filter(role='enseignant'))
        self.stdout.write('  OK')

    def _create_classes(self):
        self.stdout.write('\n[2] Creation des classes...')
        data = [
            ('6eme A', '6eme', None, 'Salle 101', 40),
            ('6eme B', '6eme', None, 'Salle 102', 40),
            ('5eme A', '5eme', None, 'Salle 201', 38),
            ('4eme A', '4eme', None, 'Salle 301', 36),
            ('3eme A', '3eme', None, 'Salle 401', 35),
            ('2nde A', '2nde', 'A4', 'Salle 501', 40),
            ('2nde D', '2nde', 'D', 'Salle 502', 38),
            ('2nde C', '2nde', 'C', 'Salle 503', 36),
            ('1ere D', '1ere', 'D', 'Salle 601', 35),
            ('1ere S', '1ere', 'C', 'Salle 602', 33),
            ('Tle D', 'Terminale', 'D', 'Salle 701', 34),
            ('Tle S', 'Terminale', 'C', 'Salle 702', 32),
        ]
        self.classes = []
        for nom, niveau_nom, serie_nom, salle, cap in data:
            serie = self.series.get(serie_nom) if serie_nom else None
            c, _ = Classe.objects.get_or_create(
                nom=nom, annee_scolaire='2025-2026',
                defaults={
                    'niveau': self.niveaux[niveau_nom], 'serie': serie,
                    'salle': salle, 'capacite': cap, 'effectif': 0,
                    'professeur_principal': self.users.get('ens_maths'),
                }
            )
            self.classes.append(c)
        self.stdout.write('  OK')

    def _create_students(self):
        self.stdout.write('\n[3] Creation des eleves...')
        fn_m = ['Kouadio', 'Kone', 'Toure', 'Ouattara', 'Diallo', 'Konan', 'Bamba', 'Yao', 'Diabate', 'Camara',
                'Dembele', 'Keita', 'Traore', 'Sylla', 'Cisse', 'Doumbia', 'Konate', 'Coulibaly', 'Bagayoko', 'Sangare']
        fn_f = ['Aminata', 'Fatou', 'Mariam', 'Awa', 'Kadiatou', 'Aissata', 'Ramatoulaye', 'Djenaba', 'Fanta', 'Salimata',
                'Bintou', 'Hawa', 'Oumou', 'Adama', 'Assetou', 'Djeneba', 'Korotoumou', 'Aicha', 'Bakary', 'Maimouna']
        ln = ['Kone', 'Toure', 'Ouattara', 'Diallo', 'Konan', 'Bamba', 'Yao', 'Diabate', 'Camara', 'Dembele',
              'Keita', 'Traore', 'Sylla', 'Cisse', 'Doumbia', 'Konate', 'Coulibaly', 'Bagayoko', 'Sangare', 'Dramane']
        count = 0
        for i, classe in enumerate(self.classes):
            n = random.randint(25, 35)
            for j in range(n):
                sexe = random.choice(['M', 'F'])
                fnl = fn_m if sexe == 'M' else fn_f
                prenom = fnl[j % len(fnl)]
                nom = ln[(i * 5 + j) % len(ln)]
                matricule = f"ELV2025{classe.id:03d}{j+1:03d}"
                username = f"eleve_{classe.id}_{j}"
                u, created = User.objects.get_or_create(username=username, defaults={
                    'email': f'{prenom.lower()}.{nom.lower()}@parent.ci',
                    'first_name': prenom, 'last_name': nom, 'role': 'eleve', 'sexe': sexe,
                    'matricule': matricule, 'nationalite': 'Ivoirienne',
                    'date_naissance': date(2008 + i % 4, (j % 12) + 1, (j % 28) + 1),
                    'is_active': True,
                })
                if created:
                    u.set_password('eleve123')
                    u.save()
                    count += 1
                Inscription.objects.get_or_create(eleve=u, annee_scolaire='2025-2026', defaults={'classe': classe, 'statut': 'actif'})
                DossierScolaire.objects.get_or_create(eleve=u, defaults={
                    'parent_contact': f'M. {nom} Pere',
                    'parent_phone': f'+225 07 {random.randint(10,99):02d} {random.randint(10,99):02d} {random.randint(10,99):02d}',
                    'parent_email': f'parent.{nom.lower()}@email.ci',
                    'adresse_complete': f'Abidjan, Cocody Bloc {random.randint(1,20)}',
                    'groupe_sanguin': random.choice(['A+', 'A-', 'B+', 'B-', 'O+', 'O-']),
                })
            classe.effectif = n
            classe.save()
        self.stdout.write(f'  {count} eleves crees')

    def _create_matieres(self):
        self.stdout.write('\n[4] Creation des matieres...')
        data = [
            ('Mathematiques', 'MAT', 4), ('Francais', 'FRA', 4), ('Anglais', 'ANG', 3),
            ('Physique-Chimie', 'PHY', 3), ('SVT', 'SVT', 3), ('Histoire-Geographie', 'HG', 2),
            ('Philosophie', 'PHI', 3), ('Education Civique', 'EC', 1),
            ('Informatique', 'INFO', 2), ('EPS', 'EPS', 1),
        ]
        self.matieres = []
        for nom, code, coef in data:
            m, _ = Matiere.objects.get_or_create(code=code, annee_scolaire='2025-2026', defaults={'nom': nom, 'coefficient': coef})
            self.matieres.append(m)
        self.stdout.write('  OK')

    def _create_affectations(self):
        self.stdout.write('\n[5] Creation des affectations...')
        count = 0
        for matiere in self.matieres:
            for classe in self.classes:
                Affectation.objects.get_or_create(matiere=matiere, classe=classe, annee_scolaire='2025-2026', defaults={
                    'enseignant': random.choice(self.teacher_list), 'heures_hebdo': random.choice([2, 3, 4])
                })
                count += 1
        self.stdout.write(f'  {count} affectations')

    def _create_evaluations(self):
        self.stdout.write('\n[6] Creation des evaluations et notes...')
        note_count = 0
        for matiere in self.matieres[:5]:
            for classe in self.classes:
                ev, _ = Evaluation.objects.get_or_create(
                    matiere=matiere, classe=classe, trimestre=1, type=self.type_eval_comp,
                    defaults={
                        'titre': f'Composition {matiere.nom} T1', 'bareme': Decimal('20'),
                        'enseignant': random.choice(self.teacher_list),
                        'date': date(2025, 11, random.randint(17, 28)),
                    }
                )
                for ins in Inscription.objects.filter(classe=classe, statut='actif'):
                    Note.objects.get_or_create(evaluation=ev, eleve=ins.eleve, defaults={'valeur': Decimal(str(round(random.uniform(6, 18), 2)))})
                    note_count += 1
        self.stdout.write(f'  {note_count} notes')

    def _create_presences(self):
        self.stdout.write('\n[7] Creation des presences...')
        count = 0
        today = date.today()
        for i in range(5):
            day = today - timedelta(days=i)
            if day.weekday() >= 5:
                continue
            for classe in self.classes[:4]:
                for ins in Inscription.objects.filter(classe=classe, statut='actif'):
                    statut = random.choices(['present', 'absent', 'retard'], weights=[85, 10, 5])[0]
                    PresenceEleve.objects.get_or_create(eleve=ins.eleve, classe=classe, date=day, defaults={
                        'statut': statut, 'enseignant': random.choice(self.teacher_list)
                    })
                    count += 1
        self.stdout.write(f'  {count} presences')

    def _create_finance(self):
        self.stdout.write('\n[8] Creation des donnees financieres...')
        frais_data = [
            ('inscription', 'Inscription', Decimal('25000')),
            ('scolarite', 'Scolarite T1', Decimal('75000')),
            ('tenue', 'Tenue', Decimal('15000')),
        ]
        frais_list = []
        for type_nom, nom, montant in frais_data:
            type_obj = TypeFrais.objects.get(nom=type_nom)
            f, _ = Frais.objects.get_or_create(type=type_obj, annee_scolaire='2025-2026', defaults={
                'montant': montant, 'description': f'{nom} 2025-2026'
            })
            frais_list.append(f)
        pay_count = 0
        for frais in frais_list:
            for ins in Inscription.objects.filter(classe=self.classes[0], statut='actif')[:20]:
                statut = random.choices(['complet', 'partiel', 'impaye'], weights=[60, 25, 15])[0]
                montant_paye = frais.montant if statut == 'complet' else (frais.montant * Decimal('0.5') if statut == 'partiel' else Decimal('0'))
                Paiement.objects.get_or_create(eleve=ins.eleve, frais=frais, defaults={
                    'montant_paye': montant_paye, 'statut': statut,
                    'mode': random.choice(['especes', 'mobile_money']),
                    'caissier': self.users['comptable'],
                })
                pay_count += 1
        self.stdout.write(f'  {pay_count} paiements')

    def _create_exams(self):
        self.stdout.write('\n[9] Creation des examens...')
        exam, _ = Examen.objects.get_or_create(titre='Composition 1er Trimestre 2025-2026', annee_scolaire='2025-2026', defaults={
            'type': 'composition', 'date_debut': date(2025, 11, 17), 'date_fin': date(2025, 11, 28), 'statut': 'planifie',
        })
        for matiere in self.matieres[:5]:
            for classe in self.classes[6:]:
                PlanExamen.objects.get_or_create(examen=exam, matiere=matiere, classe=classe, defaults={
                    'date': date(2025, 11, random.randint(17, 28)),
                    'heure_debut': f'{random.choice([7, 8, 9, 10, 13, 14])}:00',
                    'duree': random.choice([60, 90, 120, 180]), 'salle': classe.salle,
                })
        self.stdout.write('  OK')

    def _create_activities(self):
        self.stdout.write('\n[10] Creation des activites...')
        data = [
            ('Interclasses Football', 'sport', date(2025, 10, 15), 'Terrain de sport'),
            ('Journee Portes Ouvertes', 'culture', date(2025, 11, 22), "Cour de l'ecole"),
            ('Sortie Pedagogique', 'sortie', date(2025, 12, 10), 'Musee National'),
            ('Concours de Maths', 'concours', date(2025, 11, 5), 'Amphitheatre'),
            ('Club Informatique', 'club', date(2025, 9, 15), 'Salle Info'),
        ]
        for titre, type_nom, d, lieu in data:
            type_obj = TypeActivite.objects.get(nom=type_nom)
            Activite.objects.get_or_create(titre=titre, defaults={
                'type': type_obj, 'date_debut': d, 'date_fin': d, 'lieu': lieu, 'description': titre
            })
        self.stdout.write('  OK')

    def _create_divers(self):
        self.stdout.write('\n[11] Creation des donnees diverses...')
        livres = [
            ('Maths 3eme', 'Collection Delta', '978-2-218-95201-5', 'Maths', 30),
            ('Francais 3eme', 'Collection Magnard', '978-2-210-95201-5', 'Francais', 30),
            ('SVT 4eme', 'Collection Nathan', '978-2-09-172001-5', 'SVT', 25),
            ('HG 5eme', 'Collection Hatier', '978-2-218-95202-5', 'HG', 25),
            ('Physique 2nde', 'Collection Bordas', '978-2-04-732001-5', 'Sciences', 20),
        ]
        for titre, auteur, isbn, cat, nb in livres:
            Livre.objects.get_or_create(isbn=isbn, defaults={
                'titre': titre, 'auteur': auteur, 'categorie': cat,
                'nombre_exemplaires': nb, 'exemplaires_disponibles': random.randint(5, nb),
                'editeur': 'Editions scolaires', 'annee_publication': 2024,
            })
        # Sanctions
        type_sanctions = list(TypeSanction.objects.filter(nom__in=['avertissement', 'blame']))
        for ins in Inscription.objects.filter(classe=self.classes[0], statut='actif')[:3]:
            Sanction.objects.get_or_create(eleve=ins.eleve, defaults={
                'type': random.choice(type_sanctions),
                'motif': 'Trouble en classe', 'gravite': random.randint(1, 3),
                'enseignant': random.choice(self.teacher_list),
                'date': date(2025, 10, random.randint(1, 30)),
            })
        # Notifications
        type_info = TypeNotification.objects.get(nom='information')
        for u in [self.users['directeur'], self.users['censeur']]:
            Notification.objects.get_or_create(destinataire=u, titre='Bienvenue sur Smart School ERP', defaults={
                'type': type_info, 'message': 'Votre compte a ete cree avec succes.',
            })
        self.stdout.write('  OK')
