from django.db import models


class TypeFrais(models.Model):
    """Types de frais scolaires."""

    class Types(models.TextChoices):
        INSCRIPTION = 'inscription', 'Inscription'
        SCOLARITE = 'scolarite', 'Scolarité'
        TENUE = 'tenue', 'Tenue'
        CANTINE = 'cantine', 'Cantine'
        TRANSPORT = 'transport', 'Transport'
        EXAMEN = 'examen', 'Examen'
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
        verbose_name = 'Type de frais'
        verbose_name_plural = 'Types de frais'
        ordering = ['nom']

    def __str__(self):
        return self.get_nom_display()


class Frais(models.Model):
    """Frais scolaires définis pour une année."""

    type = models.ForeignKey(
        TypeFrais,
        on_delete=models.PROTECT,
        related_name='frais',
        verbose_name='Type de frais',
    )
    montant = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Montant',
    )
    annee_scolaire = models.CharField(
        max_length=9,
        verbose_name='Année scolaire',
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Frais'
        verbose_name_plural = 'Frais'
        unique_together = ['type', 'annee_scolaire']
        ordering = ['type', '-annee_scolaire']

    def __str__(self):
        return f'{self.type} - {self.montant} FCFA ({self.annee_scolaire})'


class Paiement(models.Model):
    """Paiement effectué par un élève."""

    class Modes(models.TextChoices):
        ESPECES = 'especes', 'Espèces'
        MOBILE_MONEY = 'mobile_money', 'Mobile Money'
        CARTE = 'carte', 'Carte bancaire'
        VIREMENT = 'virement', 'Virement'

    class Statuts(models.TextChoices):
        COMPLET = 'complet', 'Complet'
        PARTIEL = 'partiel', 'Partiel'
        IMPAYE = 'impaye', 'Impayé'

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='paiements',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    frais = models.ForeignKey(
        Frais,
        on_delete=models.CASCADE,
        related_name='paiements',
        verbose_name='Frais',
    )
    montant_paye = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Montant payé',
    )
    date_paiement = models.DateField(
        auto_now_add=True,
        verbose_name='Date de paiement',
    )
    mode = models.CharField(
        max_length=15,
        choices=Modes.choices,
        default=Modes.ESPECES,
        verbose_name='Mode de paiement',
    )
    reference = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Référence',
        help_text='Numéro de reçu, de transaction, etc.',
    )
    statut = models.CharField(
        max_length=10,
        choices=Statuts.choices,
        default=Statuts.PARTIEL,
        verbose_name='Statut',
    )
    recu_numero = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Numéro de reçu',
        editable=False,
    )
    caissier = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='paiements_encaisses',
        verbose_name='Caissier',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Date de création')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Date de modification')

    class Meta:
        verbose_name = 'Paiement'
        verbose_name_plural = 'Paiements'
        ordering = ['-date_paiement']

    def save(self, *args, **kwargs):
        if not self.recu_numero:
            from django.utils import timezone
            import uuid
            date_str = timezone.now().strftime('%Y%m%d')
            self.recu_numero = f'REC-{date_str}-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.eleve.get_full_name()} - {self.frais.type} ({self.montant_paye} FCFA)'


class RappelPaiement(models.Model):
    """Rappel de paiement envoyé à un élève/parent."""

    class Canaux(models.TextChoices):
        SMS = 'sms', 'SMS'
        EMAIL = 'email', 'Email'

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='rappels_paiement',
        verbose_name='Élève',
        limit_choices_to={'role': 'eleve'},
    )
    frais = models.ForeignKey(
        Frais,
        on_delete=models.CASCADE,
        related_name='rappels',
        verbose_name='Frais',
    )
    date_rappel = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de rappel',
    )
    message = models.TextField(verbose_name='Message')
    envoye = models.BooleanField(
        default=False,
        verbose_name='Envoyé',
    )
    canal = models.CharField(
        max_length=10,
        choices=Canaux.choices,
        verbose_name='Canal',
    )

    class Meta:
        verbose_name = 'Rappel de paiement'
        verbose_name_plural = 'Rappels de paiement'
        ordering = ['-date_rappel']

    def __str__(self):
        return f'Rappel {self.frais.type} - {self.eleve.get_full_name()}'
