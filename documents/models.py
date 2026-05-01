from django.db import models


class TypeDocument(models.Model):
    """Types de documents scolaires."""

    class Types(models.TextChoices):
        CERTIFICAT_NAISSANCE = 'certificat_naissance', 'Certificat de naissance'
        CERTIFICAT_SCOLARITE = 'certificat_scolarite', 'Certificat de scolarité'
        CERTIFICAT_PRESENCE = 'certificat_presence', 'Certificat de présence'
        ATTESTATION = 'attestation', 'Attestation'
        BULLETIN = 'bulletin', 'Bulletin'
        RECU = 'recu', 'Reçu'
        AUTRE = 'autre', 'Autre'

    nom = models.CharField(
        max_length=30,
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
        verbose_name = 'Type de document'
        verbose_name_plural = 'Types de document'
        ordering = ['nom']

    def __str__(self):
        return self.get_nom_display()


class Document(models.Model):
    """Document stocké dans le système."""

    eleve = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.CASCADE,
        related_name='documents',
        verbose_name='Élève',
    )
    type = models.ForeignKey(
        TypeDocument,
        on_delete=models.PROTECT,
        related_name='documents',
        verbose_name='Type de document',
    )
    titre = models.CharField(max_length=200, verbose_name='Titre')
    fichier = models.FileField(
        upload_to='documents/%Y/%m/',
        verbose_name='Fichier',
    )
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de création',
    )
    cree_par = models.ForeignKey(
        'accounts.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='documents_crees',
        verbose_name='Créé par',
    )
    valide_jusqua = models.DateField(
        null=True,
        blank=True,
        verbose_name='Valide jusqu\'au',
        help_text='Date d\'expiration du document',
    )

    class Meta:
        verbose_name = 'Document'
        verbose_name_plural = 'Documents'
        ordering = ['-date_creation']

    def __str__(self):
        return f'{self.titre} - {self.eleve.get_full_name()}'
