from django.db import models


class Examen(models.Model):
    """Session d'examen (composition, bac blanc, etc.)."""

    class Statuts(models.TextChoices):
        PLANIFIE = 'planifie', 'Planifié'
        EN_COURS = 'en_cours', 'En cours'
        TERMINE = 'termine', 'Terminé'

    titre = models.CharField(max_length=200, verbose_name='Titre')
    type = models.CharField(
        max_length=50,
        verbose_name="Type d'examen",
        help_text='Composition, Bac blanc, etc.',
    )
    date_debut = models.DateField(verbose_name='Date de début')
    date_fin = models.DateField(verbose_name='Date de fin')
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )
    statut = models.CharField(
        max_length=15,
        choices=Statuts.choices,
        default=Statuts.PLANIFIE,
        verbose_name='Statut',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Examen'
        verbose_name_plural = 'Examens'
        ordering = ['-date_debut']

    def __str__(self):
        return f'{self.titre} ({self.annee_scolaire})'


class PlanExamen(models.Model):
    """Planning détaillé des épreuves d'un examen."""

    examen = models.ForeignKey(
        Examen,
        on_delete=models.CASCADE,
        related_name='epreuves',
        verbose_name='Examen',
    )
    matiere = models.ForeignKey(
        'subjects.Matiere',
        on_delete=models.CASCADE,
        related_name='plans_examen',
        verbose_name='Matière',
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='plans_examen',
        verbose_name='Classe',
    )
    date = models.DateField(verbose_name='Date')
    heure_debut = models.TimeField(verbose_name='Heure de début')
    duree = models.PositiveSmallIntegerField(
        verbose_name='Durée (minutes)',
        help_text='Durée en minutes',
    )
    salle = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Salle',
    )

    class Meta:
        verbose_name = "Plan d'examen"
        verbose_name_plural = "Plans d'examen"
        ordering = ['date', 'heure_debut']

    def __str__(self):
        return f'{self.matiere.nom} - {self.classe} ({self.date})'


class Deliberation(models.Model):
    """Délibération pour une classe après un examen."""

    examen = models.ForeignKey(
        Examen,
        on_delete=models.CASCADE,
        related_name='deliberations',
        verbose_name='Examen',
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='deliberations',
        verbose_name='Classe',
    )
    date = models.DateField(verbose_name='Date de délibération')
    jury = models.TextField(
        blank=True,
        verbose_name='Jury',
        help_text='Membres du jury',
    )
    decisions = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Décisions',
        help_text='Format: {"eleve_id": "passe/redouble/exclu", ...}',
    )
    observations = models.TextField(
        blank=True,
        verbose_name='Observations',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    class Meta:
        verbose_name = 'Délibération'
        verbose_name_plural = 'Délibérations'
        unique_together = ['examen', 'classe']
        ordering = ['-date']

    def __str__(self):
        return f'Délibération {self.examen.titre} - {self.classe}'


class PVExamen(models.Model):
    """Procès-verbal d'examen généré après délibération."""

    deliberation = models.OneToOneField(
        Deliberation,
        on_delete=models.CASCADE,
        related_name='pv',
        verbose_name='Délibération',
    )
    contenu = models.TextField(verbose_name='Contenu du PV')
    date_generation = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de génération',
    )

    class Meta:
        verbose_name = "PV d'examen"
        verbose_name_plural = "PV d'examen"
        ordering = ['-date_generation']

    def __str__(self):
        return f'PV - {self.deliberation.examen.titre} ({self.deliberation.classe})'
