from django.db import models


class TypeBulletin(models.Model):
    """Types de bulletin."""

    nom = models.CharField(max_length=20, unique=True, verbose_name='Nom')
    description = models.CharField(max_length=100, blank=True, verbose_name='Description')

    class Meta:
        verbose_name = 'Type de bulletin'
        verbose_name_plural = 'Types de bulletin'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class BulletinTemplate(models.Model):
    """Template de bulletin personnalisable."""

    class TemplateStyle(models.TextChoices):
        CLASSIQUE = 'classique', 'Classique'
        MODERNE = 'moderne', 'Moderne'
        ELEGANT = 'elegant', 'Élégant'
        COLORFUL = 'colorful', 'Coloré'
        PROFESSIONNEL = 'professionnel', 'Professionnel'

    nom = models.CharField(max_length=100, verbose_name='Nom du template')
    style = models.CharField(
        max_length=20, choices=TemplateStyle.choices,
        default=TemplateStyle.CLASSIQUE, verbose_name='Style',
    )
    description = models.TextField(blank=True, verbose_name='Description')
    entete_bg_color = models.CharField(
        max_length=7, default='#1e3a8a', verbose_name='Couleur fond en-tête',
    )
    entete_text_color = models.CharField(
        max_length=7, default='#ffffff', verbose_name='Couleur texte en-tête',
    )
    accent_color = models.CharField(
        max_length=7, default='#2563eb', verbose_name='Couleur d\'accent',
    )
    table_header_bg = models.CharField(
        max_length=7, default='#dbeafe', verbose_name='Couleur fond en-tête tableau',
    )
    table_header_text = models.CharField(
        max_length=7, default='#1e3a8a', verbose_name='Couleur texte en-tête tableau',
    )
    table_border_color = models.CharField(
        max_length=7, default='#93c5fd', verbose_name='Couleur bordure tableau',
    )
    alt_row_color = models.CharField(
        max_length=7, default='#f0f9ff', verbose_name='Couleur lignes alternées',
    )
    footer_bg_color = models.CharField(
        max_length=7, default='#1e3a8a', verbose_name='Couleur fond pied de page',
    )
    footer_text_color = models.CharField(
        max_length=7, default='#ffffff', verbose_name='Couleur texte pied de page',
    )
    show_logo = models.BooleanField(default=True, verbose_name='Afficher le logo')
    show_moyenne_classe = models.BooleanField(default=True, verbose_name='Afficher moyenne classe')
    show_appreciation = models.BooleanField(default=True, verbose_name='Afficher appréciations')
    show_conseil_classe = models.BooleanField(default=True, verbose_name='Afficher conseil de classe')
    show_signature = models.BooleanField(default=True, verbose_name='Afficher zone signature')
    show_rang = models.BooleanField(default=True, verbose_name='Afficher le rang')
    font_size = models.CharField(max_length=5, default='11pt', verbose_name='Taille police')
    orientation = models.CharField(
        max_length=10, choices=[('portrait', 'Portrait'), ('paysage', 'Paysage')],
        default='portrait', verbose_name='Orientation',
    )
    est_defaut = models.BooleanField(default=False, verbose_name='Template par défaut')
    created_by = models.ForeignKey(
        'accounts.CustomUser', on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name='Créé par',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Template de bulletin'
        verbose_name_plural = 'Templates de bulletin'

    def __str__(self):
        return f'{self.nom} ({self.get_style_display()})'

    def save(self, *args, **kwargs):
        if self.est_defaut:
            BulletinTemplate.objects.filter(est_defaut=True).update(est_defaut=False)
        super().save(*args, **kwargs)


class Bulletin(models.Model):
    """Bulletin scolaire d'un élève."""

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='bulletins',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    classe = models.ForeignKey(
        'school_classes.Classe',
        on_delete=models.CASCADE,
        related_name='bulletins',
        verbose_name='Classe',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )
    type = models.ForeignKey(
        TypeBulletin,
        on_delete=models.PROTECT,
        related_name='bulletins',
        verbose_name='Type de bulletin',
    )
    periode = models.CharField(
        max_length=50,
        verbose_name='Période',
        help_text='Ex: 1er Trimestre, 2ème Trimestre, etc.',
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
    appreciation_generale = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Appréciation générale",
    )
    mention = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Mention',
        help_text='Encouragement, Félicitations, etc.',
    )
    conseil_classe = models.TextField(
        blank=True,
        verbose_name='Conseil de classe',
    )
    date_emission = models.DateField(
        auto_now_add=True,
        verbose_name="Date d'émission",
    )
    signature_direction = models.BooleanField(
        default=False,
        verbose_name='Signé par la direction',
    )
    # Nouveaux champs pour personnalisation
    template = models.ForeignKey(
        BulletinTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Template de design',
        help_text='Si aucun template n\'est sélectionné, le template par défaut sera utilisé',
    )
    effectif_classe = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Effectif de la classe',
    )
    decision_conseil = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Décision du conseil',
        help_text='Passe, Redouble, Exclu, etc.',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Bulletin'
        verbose_name_plural = 'Bulletins'
        unique_together = ['eleve', 'classe', 'type', 'periode', 'annee_scolaire']
        ordering = ['-annee_scolaire', '-date_emission']

    def __str__(self):
        return f'Bulletin {self.periode} - {self.eleve.get_full_name()} ({self.classe})'


class DetailBulletin(models.Model):
    """Détail des notes par matière dans un bulletin."""

    bulletin = models.ForeignKey(
        Bulletin,
        on_delete=models.CASCADE,
        related_name='details',
        verbose_name='Bulletin',
    )
    matiere = models.ForeignKey(
        'subjects.Matiere',
        on_delete=models.CASCADE,
        related_name='details_bulletins',
        verbose_name='Matière',
    )
    enseignant = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Enseignant',
        limit_choices_to={'role': 'enseignant'},
    )
    note = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Note',
    )
    note_max = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=20.00,
        verbose_name='Note maximum (barème)',
    )
    moyenne_classe = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Moyenne de la classe',
    )
    moyenne_min = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Note minimale de la classe',
    )
    moyenne_max = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Note maximale de la classe',
    )
    coefficient = models.PositiveSmallIntegerField(
        default=1,
        verbose_name='Coefficient',
    )
    note_coefficientnee = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Note coefficientnée',
    )
    appreciation = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Appréciation',
    )
    # Nouveau champ pour le type d'évaluation
    type_evaluation = models.ForeignKey(
        'grades.TypeEvaluation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Type d\'évaluation',
    )

    class Meta:
        verbose_name = 'Détail bulletin'
        verbose_name_plural = 'Détails bulletins'
        unique_together = ['bulletin', 'matiere']
        ordering = ['matiere']

    def __str__(self):
        return f'{self.matiere.nom}: {self.note}/{self.note_max}'
