from django.db import models


class TypeNotification(models.Model):
    """Types de notifications."""

    class Types(models.TextChoices):
        ABSENCE = 'absence', 'Absence'
        PAIEMENT = 'paiement', 'Paiement'
        RESULTAT = 'resultat', 'Résultat'
        INFORMATION = 'information', 'Information'
        URGENCE = 'urgence', 'Urgence'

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
        verbose_name = 'Type de notification'
        verbose_name_plural = 'Types de notification'
        ordering = ['nom']

    def __str__(self):
        return self.get_nom_display()


class Notification(models.Model):
    """Notification envoyée à un utilisateur."""

    class Canaux(models.TextChoices):
        SMS = 'sms', 'SMS'
        EMAIL = 'email', 'Email'
        WEB = 'web', 'Web'

    destinataire = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Destinataire',
    )
    type = models.ForeignKey(
        TypeNotification,
        on_delete=models.PROTECT,
        related_name='notifications',
        verbose_name='Type de notification',
    )
    titre = models.CharField(max_length=200, verbose_name='Titre')
    message = models.TextField(verbose_name='Message')
    date_envoi = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'envoi",
    )
    lu = models.BooleanField(
        default=False,
        verbose_name='Lu',
    )
    canal = models.CharField(
        max_length=10,
        choices=Canaux.choices,
        default=Canaux.WEB,
        verbose_name='Canal',
    )

    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-date_envoi']

    def __str__(self):
        return f'{self.titre} → {self.destinataire.get_full_name()}'


class MessageContact(models.Model):
    """Message interne entre utilisateurs (messagerie)."""

    expediteur = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='messages_envoyes',
        verbose_name='Expéditeur',
    )
    destinataire = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='messages_recus',
        verbose_name='Destinataire',
    )
    sujet = models.CharField(
        max_length=200,
        verbose_name='Sujet',
    )
    contenu = models.TextField(verbose_name='Contenu')
    date_envoi = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'envoi",
    )
    lu = models.BooleanField(
        default=False,
        verbose_name='Lu',
    )
    parent_reponse = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reponses',
        verbose_name='Réponse à',
    )

    class Meta:
        verbose_name = 'Message de contact'
        verbose_name_plural = 'Messages de contact'
        ordering = ['-date_envoi']

    def __str__(self):
        return f'{self.sujet} - {self.expediteur.get_full_name()} → {self.destinataire.get_full_name()}'
