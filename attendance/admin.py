from django.contrib import admin

from .models import PresenceEleve, PresenceEnseignant


@admin.register(PresenceEleve)
class PresenceEleveAdmin(admin.ModelAdmin):
    list_display = (
        'eleve', 'classe', 'date', 'statut',
        'justifie', 'enseignant',
    )
    list_filter = ('statut', 'justifie', 'date', 'classe')
    search_fields = (
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    )
    raw_id_fields = ('eleve', 'classe', 'enseignant')
    list_editable = ('statut', 'justifie')
    ordering = ('-date', 'classe', 'eleve')


@admin.register(PresenceEnseignant)
class PresenceEnseignantAdmin(admin.ModelAdmin):
    list_display = (
        'enseignant', 'matiere', 'classe', 'date',
        'heure_debut', 'heure_fin', 'statut', 'remplacant',
    )
    list_filter = ('statut', 'date', 'classe', 'matiere')
    search_fields = (
        'enseignant__first_name', 'enseignant__last_name',
        'matiere__nom', 'classe__nom',
    )
    raw_id_fields = ('enseignant', 'matiere', 'classe', 'remplacant')
    list_editable = ('statut',)
    ordering = ('-date', 'classe')
