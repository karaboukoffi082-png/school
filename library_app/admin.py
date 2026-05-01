from django.contrib import admin

from .models import Livre, Emprunt


@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = (
        'titre', 'auteur', 'isbn', 'categorie',
        'nombre_exemplaires', 'exemplaires_disponibles',
        'editeur', 'annee_publication',
    )
    list_filter = ('categorie',)
    search_fields = ('titre', 'auteur', 'isbn', 'categorie', 'editeur')
    ordering = ('titre', 'auteur')
    list_editable = ('exemplaires_disponibles',)


@admin.register(Emprunt)
class EmpruntAdmin(admin.ModelAdmin):
    list_display = (
        'livre', 'eleve', 'date_emprunt',
        'date_retour_prevue', 'date_retour_effective',
        'statut', 'penalite',
    )
    list_filter = ('statut', 'date_emprunt', 'date_retour_prevue')
    search_fields = (
        'livre__titre', 'livre__auteur',
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    )
    raw_id_fields = ('livre', 'eleve')
    list_editable = ('statut', 'penalite')
    ordering = ('-date_emprunt',)
