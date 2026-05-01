from django.db import models


class Niveau(models.Model):
    """Niveaux scolaires: 6ème à Terminale."""

    nom = models.CharField(max_length=20, unique=True, verbose_name='Nom')
    ordre = models.PositiveSmallIntegerField(unique=True, verbose_name='Ordre')

    class Meta:
        verbose_name = 'Niveau'
        verbose_name_plural = 'Niveaux'
        ordering = ['ordre']

    def __str__(self):
        return self.nom


class Serie(models.Model):
    """Séries: A4, D, C, G2, F, TI, Sans."""

    nom = models.CharField(max_length=10, unique=True, verbose_name='Nom')
    description = models.CharField(max_length=100, blank=True, verbose_name='Description')

    class Meta:
        verbose_name = 'Série'
        verbose_name_plural = 'Séries'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Classe(models.Model):
    """Classe / division scolaire."""

    nom = models.CharField(max_length=50, verbose_name='Nom')
    niveau = models.ForeignKey(
        Niveau,
        on_delete=models.PROTECT,
        related_name='classes',
        verbose_name='Niveau',
    )
    serie = models.ForeignKey(
        Serie,
        on_delete=models.PROTECT,
        related_name='classes',
        blank=True,
        null=True,
        verbose_name='Série',
    )
    capacite = models.PositiveSmallIntegerField(
        default=40,
        verbose_name='Capacité',
    )
    salle = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Salle',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
        help_text='Format: 2025-2026',
    )
    professeur_principal = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='classes_prof_principal',
        verbose_name='Professeur principal',
        limit_choices_to={'role': 'enseignant'},
    )
    effectif = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Effectif',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Classe'
        verbose_name_plural = 'Classes'
        unique_together = ['nom', 'niveau', 'serie', 'annee_scolaire']
        ordering = ['niveau', 'serie', 'nom']

    def __str__(self):
        if self.serie:
            return f'{self.nom} ({self.niveau} {self.serie})'
        return f'{self.nom} ({self.niveau})'


class Inscription(models.Model):
    """Inscription d'un élève dans une classe."""

    class Statuts(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        TRANSFERE = 'transferre', 'Transféré'
        ABANDON = 'abandon', 'Abandon'

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='inscriptions',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    classe = models.ForeignKey(
        Classe,
        on_delete=models.CASCADE,
        related_name='inscriptions',
        verbose_name='Classe',
    )
    date_inscription = models.DateField(
        auto_now_add=True,
        verbose_name="Date d'inscription",
    )
    statut = models.CharField(
        max_length=15,
        choices=Statuts.choices,
        default=Statuts.ACTIF,
        verbose_name='Statut',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )

    class Meta:
        verbose_name = 'Inscription'
        verbose_name_plural = 'Inscriptions'
        unique_together = ['eleve', 'classe', 'annee_scolaire']
        ordering = ['-annee_scolaire', 'classe', 'eleve']

    def __str__(self):
        return f'{self.eleve.get_full_name()} → {self.classe} ({self.annee_scolaire})'


class Etablissement(models.Model):
    """Configuration de l'établissement scolaire."""

    nom = models.CharField(max_length=200, verbose_name='Nom de l\'établissement')
    slogan = models.CharField(max_length=300, blank=True, verbose_name='Devise / Slogan')
    adresse = models.TextField(blank=True, verbose_name='Adresse')
    telephone = models.CharField(max_length=50, blank=True, verbose_name='Téléphone')
    email = models.EmailField(blank=True, verbose_name='Email')
    site_web = models.URLField(blank=True, verbose_name='Site web')
    logo = models.ImageField(
        upload_to='etablissement/logo/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='Logo de l\'établissement',
        help_text='Logo affiché sur les bulletins et documents officiels',
    )
    entete_bg_color = models.CharField(
        max_length=7, default='#1e3a8a', verbose_name='Couleur d\'en-tête',
        help_text='Code hexadécimal, ex: #1e3a8a (bleu foncé)',
    )
    entete_text_color = models.CharField(
        max_length=7, default='#ffffff', verbose_name='Couleur texte en-tête',
    )
    accent_color = models.CharField(
        max_length=7, default='#2563eb', verbose_name='Couleur d\'accent',
        help_text='Utilisée pour les bordures, titres et éléments clés',
    )
    table_header_color = models.CharField(
        max_length=7, default='#dbeafe', verbose_name='Couleur en-tête tableau',
    )
    table_alt_row_color = models.CharField(
        max_length=7, default='#f0f9ff', verbose_name='Couleur ligne alternative',
    )
    footer_bg_color = models.CharField(
        max_length=7, default='#1e3a8a', verbose_name='Couleur pied de page',
    )
    footer_text_color = models.CharField(
        max_length=7, default='#ffffff', verbose_name='Couleur texte pied de page',
    )
    bulletin_font_size = models.CharField(
        max_length=5, default='11pt', verbose_name='Taille police bulletin',
        help_text='Taille de police pour le bulletin PDF (ex: 10pt, 11pt, 12pt)',
    )
    bulletin_orientation = models.CharField(
        max_length=10, choices=[('portrait', 'Portrait'), ('paysage', 'Paysage')],
        default='portrait', verbose_name='Orientation du bulletin',
    )
    annee_scolaire_courante = models.CharField(
        max_length=9, blank=True, verbose_name='Année scolaire courante',
        help_text='Ex: 2025-2026',
    )
    directeur_nom = models.CharField(
        max_length=200, blank=True, verbose_name='Nom du Directeur',
    )
    censeur_nom = models.CharField(
        max_length=200, blank=True, verbose_name='Nom du Censeur',
    )
    ville = models.CharField(max_length=100, blank=True, verbose_name='Ville')
    pays = models.CharField(max_length=100, default='Côte d\'Ivoire', verbose_name='Pays')
    bp = models.CharField(max_length=50, blank=True, verbose_name='Boîte postale')
    ifu = models.CharField(max_length=50, blank=True, verbose_name='IFU')
    rccm = models.CharField(max_length=50, blank=True, verbose_name='RCCM')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Établissement'
        verbose_name_plural = 'Établissements'

    def __str__(self):
        return self.nom
