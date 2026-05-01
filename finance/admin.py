from django.contrib import admin

from .models import TypeFrais, Frais, Paiement, RappelPaiement


@admin.register(TypeFrais)
class TypeFraisAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)
    ordering = ('nom',)


@admin.register(Frais)
class FraisAdmin(admin.ModelAdmin):
    list_display = ('type', 'montant', 'annee_scolaire', 'description')
    list_filter = ('type', 'annee_scolaire')
    search_fields = ('description', 'annee_scolaire')
    raw_id_fields = ('type',)
    list_editable = ('montant',)
    ordering = ('type', '-annee_scolaire')


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = (
        'recu_numero', 'eleve', 'frais', 'montant_paye',
        'date_paiement', 'mode', 'statut', 'caissier',
    )
    list_filter = ('mode', 'statut', 'date_paiement', 'frais')
    search_fields = (
        'eleve__first_name', 'eleve__last_name',
        'eleve__matricule', 'recu_numero', 'reference',
    )
    raw_id_fields = ('eleve', 'frais', 'caissier')
    readonly_fields = ('recu_numero', 'date_paiement')
    list_editable = ('statut',)
    ordering = ('-date_paiement',)


@admin.register(RappelPaiement)
class RappelPaiementAdmin(admin.ModelAdmin):
    list_display = (
        'eleve', 'frais', 'date_rappel',
        'canal', 'envoye',
    )
    list_filter = ('canal', 'envoye')
    search_fields = (
        'eleve__first_name', 'eleve__last_name',
        'eleve__matricule', 'message',
    )
    raw_id_fields = ('eleve', 'frais')
    list_editable = ('envoye',)
    ordering = ('-date_rappel',)
