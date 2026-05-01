from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class TypeSanction(models.Model):
    """Types de sanctions disciplinaires."""

    class Types(models.TextChoices):
        AVERTISSEMENT = 'avertissement', 'Avertissement'
        BLAME = 'blâme', 'Blâme'
        MISE_A_PIED = 'mise_a_pied', 'Mise à pied'
        EXCLUSION_TEMPO = 'exclusion_temporaire', 'Exclusion temporaire'
        EXCLUSION_DEFIN = 'exclusion_definitive', 'Exclusion définitive'
        CONVOCATION_PARENT = 'convocation_parent', 'Convocation parent'

    nom = models.CharField(
        max_length=25,
        choices=Types.choices,
        unique=True,
        verbose_name='Nom',
    )
    gravite = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Gravité',
        help_text='1 (mineur) à 5 (très grave)',
    )
    description = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Description',
    )

    class Meta:
        verbose_name = 'Type de sanction'
        verbose_name_plural = 'Types de sanction'
        ordering = ['gravite', 'nom']

    def __str__(self):
        return self.get_nom_display()


class Sanction(models.Model):
    """Sanction disciplinaire appliquée à un élève."""

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='sanctions',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    type = models.ForeignKey(
        TypeSanction,
        on_delete=models.PROTECT,
        related_name='sanctions',
        verbose_name='Type de sanction',
    )
    motif = models.TextField(verbose_name='Motif')
    date = models.DateField(verbose_name='Date de la sanction')
    gravite = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Gravité',
        help_text='1 (mineur) à 5 (très grave)',
    )
    enseignant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='sanctions_donnes',
        verbose_name='Enseignant (rapporteur)',
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description détaillée',
    )
    duree_exclusion = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Durée d'exclusion (jours)",
        help_text='En cas de mise à pied ou exclusion temporaire',
    )
    parent_convoc = models.BooleanField(
        default=False,
        verbose_name='Parent convoqué',
    )
    date_convocation = models.DateField(
        null=True,
        blank=True,
        verbose_name='Date de convocation du parent',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Sanction'
        verbose_name_plural = 'Sanctions'
        ordering = ['-date', '-gravite']

    def __str__(self):
        return f'{self.type} - {self.eleve.get_full_name()} ({self.date})'
