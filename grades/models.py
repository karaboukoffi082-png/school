from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class TypeEvaluation(models.Model):
    """Types d'évaluation."""

    nom = models.CharField(max_length=30, unique=True, verbose_name='Nom')
    description = models.CharField(max_length=100, blank=True, verbose_name='Description')

    class Meta:
        verbose_name = "Type d'évaluation"
        verbose_name_plural = "Types d'évaluation"
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Evaluation(models.Model):
    """Évaluation (interrogation, devoir, composition, etc.)."""

    matiere = models.ForeignKey(
        'subjects.Matiere',
        on_delete=models.CASCADE,
        related_name='evaluations',
        verbose_name='Matière',
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='evaluations',
        verbose_name='Classe',
    )
    enseignant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='evaluations_crees',
        verbose_name='Enseignant',
        limit_choices_to={'role': 'enseignant'},
    )
    type = models.ForeignKey(
        TypeEvaluation,
        on_delete=models.PROTECT,
        related_name='evaluations',
        verbose_name="Type d'évaluation",
    )
    titre = models.CharField(
        max_length=100,
        verbose_name='Titre',
    )
    date = models.DateField(verbose_name='Date')
    trimestre = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        verbose_name='Trimestre',
    )
    bareme = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=20.00,
        verbose_name='Barème',
        help_text='Note maximale possible',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Évaluation'
        verbose_name_plural = 'Évaluations'
        ordering = ['-date', 'classe', 'matiere']

    def __str__(self):
        return f'{self.titre} - {self.classe} ({self.matiere.nom})'


class Note(models.Model):
    """Note d'un élève à une évaluation."""

    evaluation = models.ForeignKey(
        Evaluation,
        on_delete=models.CASCADE,
        related_name='notes',
        verbose_name='Évaluation',
    )
    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='notes',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    valeur = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name='Note',
    )
    appreciation = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Appréciation',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Note'
        verbose_name_plural = 'Notes'
        unique_together = ['evaluation', 'eleve']

    def __str__(self):
        return f'{self.eleve.get_full_name()} - {self.evaluation.titre}: {self.valeur}/{self.evaluation.bareme}'
