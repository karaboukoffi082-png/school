from django.contrib import admin

from .models import DossierScolaire, HistoriqueScolaire


@admin.register(DossierScolaire)
class DossierScolaireAdmin(admin.ModelAdmin):
    list_display = (
        'eleve', 'parent_contact', 'parent_phone',
        'documents_complets', 'created_at',
    )
    list_filter = ('documents_complets',)
    search_fields = (
        'eleve__first_name', 'eleve__last_name',
        'eleve__matricule', 'parent_contact', 'parent_phone',
    )
    raw_id_fields = ('eleve',)
    fieldsets = (
        ('Élève', {
            'fields': ('eleve',)
        }),
        ('Contact Parent', {
            'fields': ('parent_contact', 'parent_phone', 'parent_email')
        }),
        ('Adresse', {
            'fields': ('adresse_complete',)
        }),
        ('Informations Médicales', {
            'fields': ('groupe_sanguin', 'allergies', 'maladies_chroniques')
        }),
        ('Validation', {
            'fields': ('documents_complets',)
        }),
    )


@admin.register(HistoriqueScolaire)
class HistoriqueScolaireAdmin(admin.ModelAdmin):
    list_display = (
        'eleve', 'classe', 'annee_scolaire',
        'moyenne_generale', 'rang', 'decision',
    )
    list_filter = ('annee_scolaire', 'decision', 'classe')
    search_fields = (
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    )
    raw_id_fields = ('eleve', 'classe')
