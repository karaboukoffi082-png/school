from django.core.validators import MinValueValidator
from django.db import models


class Livre(models.Model):
    """Livre de la bibliothèque."""

    titre = models.CharField(max_length=200, verbose_name='Titre')
    auteur = models.CharField(max_length=150, verbose_name='Auteur')
    isbn = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        verbose_name='ISBN',
    )
    categorie = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Catégorie',
    )
    nombre_exemplaires = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name="Nombre d'exemplaires",
    )
    exemplaires_disponibles = models.PositiveSmallIntegerField(
        default=1,
        verbose_name='Exemplaires disponibles',
    )
    editeur = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='Éditeur',
    )
    annee_publication = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name='Année de publication',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Livre'
        verbose_name_plural = 'Livres'
        ordering = ['titre', 'auteur']

    def __str__(self):
        return f'{self.titre} - {self.auteur}'


class Emprunt(models.Model):
    """Emprunt d'un livre par un élève."""

    class Statuts(models.TextChoices):
        EN_COURS = 'en_cours', 'En cours'
        RETOURNE = 'retourne', 'Retourné'
        EN_RETARD = 'en_retard', 'En retard'

    livre = models.ForeignKey(
        Livre,
        on_delete=models.CASCADE,
        related_name='emprunts',
        verbose_name='Livre',
    )
    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='emprunts',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    date_emprunt = models.DateField(
        auto_now_add=True,
        verbose_name="Date d'emprunt",
    )
    date_retour_prevue = models.DateField(
        verbose_name='Date de retour prévue',
    )
    date_retour_effective = models.DateField(
        null=True,
        blank=True,
        verbose_name='Date de retour effective',
    )
    statut = models.CharField(
        max_length=15,
        choices=Statuts.choices,
        default=Statuts.EN_COURS,
        verbose_name='Statut',
    )
    penalite = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        default=0.00,
        verbose_name='Pénalité (FCFA)',
        help_text='Frais de retard',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Emprunt'
        verbose_name_plural = 'Emprunts'
        ordering = ['-date_emprunt']

    def __str__(self):
        return f'{self.eleve.get_full_name()} - {self.livre.titre} ({self.get_statut_display()})'
