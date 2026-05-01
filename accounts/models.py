from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Utilisateur personnalisé avec rôles."""

    class Sexes(models.TextChoices):
        MASCULIN = 'M', 'Masculin'
        FEMININ = 'F', 'Féminin'

    class Roles(models.TextChoices):
        SUPER_ADMIN = 'super_admin', 'Super Administrateur'
        DIRECTEUR = 'directeur', 'Directeur'
        CENSEUR = 'censeur', 'Censeur'
        SURVEILLANT = 'surveillant', 'Surveillant'
        COMPTABLE = 'comptable', 'Comptable'
        ENSEIGNANT = 'enseignant', 'Enseignant'
        SECRETAIRE = 'secretaire', 'Secrétaire'
        ELEVE = 'eleve', 'Élève'
        PARENT = 'parent', 'Parent'

    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.ELEVE,
        verbose_name='Rôle',
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Téléphone',
    )
    matricule = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Matricule',
    )
    photo = models.ImageField(
        upload_to='photos/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='Photo',
    )
    adresse = models.TextField(
        blank=True,
        verbose_name='Adresse',
    )
    date_naissance = models.DateField(
        blank=True,
        null=True,
        verbose_name='Date de naissance',
    )
    sexe = models.CharField(
        max_length=1,
        choices=Sexes.choices,
        blank=True,
        verbose_name='Sexe',
    )
    nationalite = models.CharField(
        max_length=100,
        blank=True,
        default='Ivoirienne',
        verbose_name='Nationalité',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de création',
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Date de modification',
    )

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.matricule})'


class ParentProfile(models.Model):
    """Profil parent liant un parent (user) à un élève (user)."""

    parent = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='parent_profiles',
        verbose_name='Parent',
        limit_choices_to={'role': CustomUser.Roles.PARENT},
    )
    eleve = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='eleve_parent_profiles',
        verbose_name='Élève',
        limit_choices_to={'role': CustomUser.Roles.ELEVE},
    )
    relation = models.CharField(
        max_length=30,
        blank=True,
        verbose_name='Lien de parenté',
        help_text='Père, Mère, Tuteur, etc.',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    class Meta:
        verbose_name = 'Profil parent'
        verbose_name_plural = 'Profils parents'
        unique_together = ['parent', 'eleve']

    def __str__(self):
        return f'{self.parent.get_full_name()} - Parent de {self.eleve.get_full_name()}'


class RolePermission(models.Model):
    """Permissions dynamiques par rôle et par module.
    L'administrateur peut configurer qui peut voir, créer,
    modifier ou supprimer dans chaque partie du système.
    """

    # Tous les modules disponibles dans le système
    MODULES = [
        ('dashboard', 'Tableau de bord'),
        ('students', 'Élèves'),
        ('classes', 'Classes'),
        ('teachers', 'Enseignants'),
        ('subjects', 'Matières'),
        ('timetable', 'Emploi du temps'),
        ('attendance', 'Présences'),
        ('grades', 'Notes & Évaluations'),
        ('exams', 'Examens'),
        ('bulletins', 'Bulletins'),
        ('finance', 'Comptabilité'),
        ('library', 'Bibliothèque'),
        ('discipline', 'Discipline'),
        ('activities', 'Activités'),
        ('communication', 'Communication'),
        ('documents', 'Documents'),
        ('permissions', 'Gestion des permissions'),
    ]

    role = models.CharField(
        max_length=20,
        choices=CustomUser.Roles.choices,
        verbose_name='Rôle',
        db_index=True,
    )
    module = models.CharField(
        max_length=30,
        choices=MODULES,
        verbose_name='Module',
        db_index=True,
    )
    can_view = models.BooleanField(
        default=True,
        verbose_name='Voir',
        help_text='Peut accéder et consulter ce module',
    )
    can_create = models.BooleanField(
        default=False,
        verbose_name='Créer',
        help_text='Peut créer de nouveaux éléments dans ce module',
    )
    can_edit = models.BooleanField(
        default=False,
        verbose_name='Modifier',
        help_text='Peut modifier les éléments existants',
    )
    can_delete = models.BooleanField(
        default=False,
        verbose_name='Supprimer',
        help_text='Peut supprimer des éléments',
    )

    class Meta:
        verbose_name = 'Permission de rôle'
        verbose_name_plural = 'Permissions des rôles'
        unique_together = ['role', 'module']
        ordering = ['role', 'module']

    def __str__(self):
        return f'{self.get_role_display()} → {self.get_module_display()}'

    @staticmethod
    def get_module_label(module_code):
        """Retourne le label d'un module à partir de son code."""
        for code, label in RolePermission.MODULES:
            if code == module_code:
                return label
        return module_code

    @staticmethod
    def get_all_modules():
        """Retourne tous les modules disponibles."""
        return [{'code': code, 'label': label} for code, label in RolePermission.MODULES]

    @staticmethod
    def has_permission(role, module, action='can_view'):
        """Vérifie si un rôle a une permission spécifique sur un module."""
        try:
            perm = RolePermission.objects.get(role=role, module=module)
            return getattr(perm, action, False)
        except RolePermission.DoesNotExist:
            return False

    @staticmethod
    def get_user_permissions(user):
        """Retourne toutes les permissions d'un utilisateur (format dict pour le frontend)."""
        if not user or not user.is_authenticated:
            return {}
        perms = RolePermission.objects.filter(role=user.role)
        result = {}
        for perm in perms:
            result[perm.module] = {
                'can_view': perm.can_view,
                'can_create': perm.can_create,
                'can_edit': perm.can_edit,
                'can_delete': perm.can_delete,
            }
        return result

    @staticmethod
    def get_allowed_modules(role):
        """Retourne la liste des modules visibles pour un rôle."""
        return list(
            RolePermission.objects.filter(
                role=role, can_view=True
            ).values_list('module', flat=True)
        )

    @staticmethod
    def init_default_permissions():
        """Initialise les permissions par défaut pour tous les rôles."""
        from django.db import transaction

        defaults = {
            'super_admin': {m: {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': True} for m, _ in RolePermission.MODULES},
            'directeur': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'students': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': True},
                'classes': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': True},
                'teachers': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'subjects': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'timetable': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'attendance': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'grades': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'exams': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'bulletins': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'finance': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'discipline': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': True, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
            'censeur': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'students': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'classes': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'teachers': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'subjects': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'attendance': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'grades': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'exams': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'bulletins': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'discipline': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'timetable': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'finance': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
            'surveillant': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'students': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'classes': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'attendance': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'discipline': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'timetable': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'subjects': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'teachers': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'grades': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'exams': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'bulletins': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'finance': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
            'comptable': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'finance': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'students': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'classes': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'subjects': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'teachers': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'timetable': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'attendance': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'grades': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'exams': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'bulletins': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'discipline': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
            'enseignant': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'students': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'classes': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'subjects': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'timetable': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'attendance': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'grades': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'exams': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'bulletins': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'discipline': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'finance': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'teachers': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
            'secretaire': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'students': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'classes': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'teachers': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'subjects': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'timetable': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'attendance': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'grades': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'exams': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'bulletins': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'finance': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'discipline': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': True, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': True, 'can_create': True, 'can_edit': True, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
            'eleve': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'bulletins': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'timetable': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'attendance': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'grades': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'exams': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'students': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'classes': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'teachers': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'subjects': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'finance': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'discipline': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
            'parent': {
                'dashboard': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'bulletins': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'timetable': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'attendance': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'grades': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'exams': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'communication': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'finance': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'activities': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'documents': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'students': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'classes': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'teachers': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'subjects': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'library': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'discipline': {'can_view': True, 'can_create': False, 'can_edit': False, 'can_delete': False},
                'permissions': {'can_view': False, 'can_create': False, 'can_edit': False, 'can_delete': False},
            },
        }

        with transaction.atomic():
            for role, modules in defaults.items():
                for module, perms in modules.items():
                    RolePermission.objects.update_or_create(
                        role=role,
                        module=module,
                        defaults=perms,
                    )


class TeacherProfile(models.Model):
    """Profil enseignant lié à un utilisateur."""

    class Grades(models.TextChoices):
        CERTIFIE = 'certifie', 'Certifié'
        AGREGE = 'agree', 'Agrégé'
        CONTRACTUEL = 'contractuel', 'Contractuel'
        STAGIAIRE = 'stagiaire', 'Stagiaire'
        VACATAIRE = 'vacataire', 'Vacataire'

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='teacher_profile',
        verbose_name='Enseignant',
        limit_choices_to={'role': CustomUser.Roles.ENSEIGNANT},
    )
    specialite = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Spécialité',
    )
    grade = models.CharField(
        max_length=20,
        choices=Grades.choices,
        blank=True,
        verbose_name='Grade',
    )
    date_embauche = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date d'embauche",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Profil enseignant'
        verbose_name_plural = 'Profils enseignants'

    def __str__(self):
        return f'{self.user.get_full_name()} - {self.get_grade_display() or "Enseignant"}'
