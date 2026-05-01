from django.db import models


class PresenceEleve(models.Model):
    """Présence / absence d'un élève."""

    class Statuts(models.TextChoices):
        PRESENT = 'present', 'Présent'
        ABSENT = 'absent', 'Absent'
        RETARD = 'retard', 'Retard'

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='presences',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='presences_eleves',
        verbose_name='Classe',
    )
    date = models.DateField(verbose_name='Date')
    statut = models.CharField(
        max_length=10,
        choices=Statuts.choices,
        default=Statuts.PRESENT,
        verbose_name='Statut',
    )
    motif = models.TextField(
        blank=True,
        verbose_name='Motif',
    )
    justifie = models.BooleanField(
        default=False,
        verbose_name='Justifié',
    )
    enseignant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='presences_appellees',
        verbose_name='Enseignant (appel)',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    class Meta:
        verbose_name = 'Présence élève'
        verbose_name_plural = 'Présences élèves'
        unique_together = ['eleve', 'classe', 'date']
        ordering = ['-date', 'classe', 'eleve']

    def __str__(self):
        return f'{self.eleve.get_full_name()} - {self.date} ({self.get_statut_display()})'


class PresenceEnseignant(models.Model):
    """Présence / absence d'un enseignant."""

    class Statuts(models.TextChoices):
        PRESENT = 'present', 'Présent'
        ABSENT = 'absent', 'Absent'
        RETARD = 'retard', 'Retard'

    enseignant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='presences_enseignant',
        verbose_name='Enseignant',
        limit_choices_to={'role': 'enseignant'},
    )
    matiere = models.ForeignKey(
        'subjects.Matiere',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='presences_enseignants',
        verbose_name='Matière',
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='presences_enseignants',
        verbose_name='Classe',
    )
    date = models.DateField(verbose_name='Date')
    heure_debut = models.TimeField(verbose_name='Heure de début')
    heure_fin = models.TimeField(verbose_name='Heure de fin')
    statut = models.CharField(
        max_length=10,
        choices=Statuts.choices,
        default=Statuts.PRESENT,
        verbose_name='Statut',
    )
    motif = models.TextField(
        blank=True,
        verbose_name='Motif',
    )
    remplacant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='remplacements',
        verbose_name='Remplaçant',
        limit_choices_to={'role': 'enseignant'},
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    class Meta:
        verbose_name = "Présence enseignant"
        verbose_name_plural = "Présences enseignants"
        unique_together = ['enseignant', 'classe', 'date']
        ordering = ['-date', 'classe']

    def __str__(self):
        return f'{self.enseignant.get_full_name()} - {self.date} ({self.get_statut_display()})'
