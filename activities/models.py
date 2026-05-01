from django.db import models


class TypeActivite(models.Model):
    """Types d'activités parascolaires."""

    class Types(models.TextChoices):
        SPORT = 'sport', 'Sport'
        CULTURE = 'culture', 'Culture'
        SORTIE = 'sortie', 'Sortie pédagogique'
        CLUB = 'club', 'Club'
        CONCOURS = 'concours', 'Concours'
        AUTRE = 'autre', 'Autre'

    nom = models.CharField(
        max_length=20,
        choices=Types.choices,
        unique=True,
        verbose_name='Nom',
    )
    description = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Description',
    )

    class Meta:
        verbose_name = "Type d'activité"
        verbose_name_plural = "Types d'activité"
        ordering = ['nom']

    def __str__(self):
        return self.get_nom_display()


class Activite(models.Model):
    """Activité parascolaire ou événement."""

    titre = models.CharField(max_length=200, verbose_name='Titre')
    type = models.ForeignKey(
        TypeActivite,
        on_delete=models.PROTECT,
        related_name='activites',
        verbose_name="Type d'activité",
    )
    description = models.TextField(blank=True, verbose_name='Description')
    date_debut = models.DateField(verbose_name='Date de début')
    date_fin = models.DateField(verbose_name='Date de fin')
    lieu = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Lieu',
    )
    organisateur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='activites_organisees',
        verbose_name='Organisateur',
    )
    photo = models.ImageField(
        upload_to='activites/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='Photo',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        blank=True,
        verbose_name='Année scolaire',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Activité'
        verbose_name_plural = 'Activités'
        ordering = ['-date_debut']

    def __str__(self):
        return f'{self.titre} ({self.type})'


class Participation(models.Model):
    """Participation d'un élève à une activité."""

    activite = models.ForeignKey(
        Activite,
        on_delete=models.CASCADE,
        related_name='participations',
        verbose_name='Activité',
    )
    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='participations',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    role = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Rôle',
        help_text='Participant, Capitaine, Président, etc.',
    )
    date_inscription = models.DateField(
        auto_now_add=True,
        verbose_name="Date d'inscription",
    )

    class Meta:
        verbose_name = 'Participation'
        verbose_name_plural = 'Participations'
        unique_together = ['activite', 'eleve']
        ordering = ['activite', 'eleve']

    def __str__(self):
        return f'{self.eleve.get_full_name()} - {self.activite.titre}'
