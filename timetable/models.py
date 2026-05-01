from django.db import models


class CreneauHoraire(models.Model):
    """Créneau horaire pour l'emploi du temps."""

    class Jours(models.TextChoices):
        LUNDI = 'lundi', 'Lundi'
        MARDI = 'mardi', 'Mardi'
        MERCREDI = 'mercredi', 'Mercredi'
        JEUDI = 'jeudi', 'Jeudi'
        VENDREDI = 'vendredi', 'Vendredi'
        SAMEDI = 'samedi', 'Samedi'

    jour = models.CharField(
        max_length=10,
        choices=Jours.choices,
        verbose_name='Jour',
    )
    heure_debut = models.TimeField(verbose_name='Heure de début')
    heure_fin = models.TimeField(verbose_name='Heure de fin')
    ordre = models.PositiveSmallIntegerField(
        default=1,
        verbose_name='Ordre dans la journée',
    )

    class Meta:
        verbose_name = 'Créneau horaire'
        verbose_name_plural = 'Créneaux horaires'
        ordering = ['ordre', 'jour', 'heure_debut']

    def __str__(self):
        return f'{self.get_jour_display()} {self.heure_debut.strftime("%H:%M")}-{self.heure_fin.strftime("%H:%M")}'


class EmploiDuTemps(models.Model):
    """Emploi du temps (programmation hebdomadaire)."""

    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='emplois_du_temps',
        verbose_name='Classe',
    )
    matiere = models.ForeignKey(
        'subjects.Matiere',
        on_delete=models.CASCADE,
        related_name='emplois_du_temps',
        verbose_name='Matière',
    )
    enseignant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='emplois_du_temps',
        verbose_name='Enseignant',
        limit_choices_to={'role': 'enseignant'},
    )
    creneau = models.ForeignKey(
        CreneauHoraire,
        on_delete=models.CASCADE,
        related_name='emplois_du_temps',
        verbose_name='Créneau horaire',
    )
    salle = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Salle',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )

    class Meta:
        verbose_name = "Emploi du temps"
        verbose_name_plural = "Emplois du temps"
        unique_together = ['classe', 'creneau', 'annee_scolaire']
        ordering = ['classe', 'creneau']

    def __str__(self):
        return f'{self.classe} - {self.matiere.nom} ({self.creneau})'


class Evenement(models.Model):
    """Événement scolaire."""

    class Types(models.TextChoices):
        FERIE = 'ferie', 'Jour férié'
        REUNION = 'reunion', 'Réunion'
        CONFERENCE = 'conference', 'Conférence'

    titre = models.CharField(max_length=200, verbose_name='Titre')
    description = models.TextField(blank=True, verbose_name='Description')
    date_debut = models.DateTimeField(verbose_name='Date de début')
    date_fin = models.DateTimeField(verbose_name='Date de fin')
    type = models.CharField(
        max_length=15,
        choices=Types.choices,
        verbose_name="Type d'événement",
    )
    concerne_tous = models.BooleanField(
        default=False,
        verbose_name='Concerne tous',
        help_text='Si coché, visible par tous les utilisateurs',
    )
    classes_concernees = models.ManyToManyField(
        'school_classes.Classe',
        blank=True,
        related_name='evenements',
        verbose_name='Classes concernées',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Événement'
        verbose_name_plural = 'Événements'
        ordering = ['-date_debut']

    def __str__(self):
        return f'{self.titre} ({self.get_type_display()})'
