from django.db import models


class Matiere(models.Model):
    """Matière enseignée."""

    nom = models.CharField(max_length=100, verbose_name='Nom')
    code = models.CharField(max_length=20, unique=True, verbose_name='Code')
    coefficient = models.PositiveSmallIntegerField(
        default=1,
        verbose_name='Coefficient',
    )
    description = models.TextField(blank=True, verbose_name='Description')
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Matière'
        verbose_name_plural = 'Matières'
        ordering = ['nom']

    def __str__(self):
        return f'{self.nom} ({self.code})'


class Affectation(models.Model):
    """Affectation d'un enseignant à une matière dans une classe."""

    matiere = models.ForeignKey(
        Matiere,
        on_delete=models.CASCADE,
        related_name='affectations',
        verbose_name='Matière',
    )
    enseignant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='affectations',
        verbose_name='Enseignant',
        limit_choices_to={'role': 'enseignant'},
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='affectations',
        verbose_name='Classe',
    )
    heures_hebdo = models.PositiveSmallIntegerField(
        default=2,
        verbose_name='Heures hebdomadaires',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    class Meta:
        verbose_name = 'Affectation'
        verbose_name_plural = 'Affectations'
        unique_together = ['matiere', 'enseignant', 'classe', 'annee_scolaire']
        ordering = ['classe', 'matiere']

    def __str__(self):
        return f'{self.matiere.nom} - {self.classe} ({self.enseignant.get_full_name()})'
