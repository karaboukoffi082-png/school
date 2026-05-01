from django.db import models


class DossierScolaire(models.Model):
    """Dossier scolaire détaillé d'un élève."""

    eleve = models.OneToOneField(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='dossier_scolaire',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    parent_contact = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Contact parent',
    )
    parent_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Téléphone parent',
    )
    parent_email = models.EmailField(
        blank=True,
        verbose_name='Email parent',
    )
    adresse_complete = models.TextField(
        blank=True,
        verbose_name='Adresse complète',
    )
    groupe_sanguin = models.CharField(
        max_length=5,
        blank=True,
        verbose_name='Groupe sanguin',
        help_text='A+, A-, B+, B-, AB+, AB-, O+, O-',
    )
    allergies = models.TextField(
        blank=True,
        verbose_name='Allergies',
    )
    maladies_chroniques = models.TextField(
        blank=True,
        verbose_name='Maladies chroniques',
    )
    documents_complets = models.BooleanField(
        default=False,
        verbose_name='Documents complets',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Dossier scolaire'
        verbose_name_plural = 'Dossiers scolaires'

    def __str__(self):
        return f'Dossier de {self.eleve.get_full_name()}'


class HistoriqueScolaire(models.Model):
    """Historique scolaire d'un élève par année."""

    class Decisions(models.TextChoices):
        PASSE = 'passe', 'Passé'
        REDOUBLE = 'redouble', 'Redoublé'
        EXCLU = 'exclu', 'Exclu'

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='historique_scolaire',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='historiques',
        verbose_name='Classe',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )
    moyenne_generale = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Moyenne générale',
    )
    rang = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name='Rang',
    )
    decision = models.CharField(
        max_length=15,
        choices=Decisions.choices,
        blank=True,
        verbose_name='Décision',
    )
    observations = models.TextField(
        blank=True,
        verbose_name='Observations',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')

    class Meta:
        verbose_name = 'Historique scolaire'
        verbose_name_plural = 'Historiques scolaires'
        unique_together = ['eleve', 'classe', 'annee_scolaire']
        ordering = ['-annee_scolaire']

    def __str__(self):
        return f'{self.eleve.get_full_name()} - {self.classe} ({self.annee_scolaire})'
