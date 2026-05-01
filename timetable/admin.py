from django.contrib import admin

from .models import CreneauHoraire, EmploiDuTemps, Evenement


@admin.register(CreneauHoraire)
class CreneauHoraireAdmin(admin.ModelAdmin):
    list_display = ('jour_display', 'heure_debut', 'heure_fin', 'ordre')
    list_filter = ('jour',)
    ordering = ('ordre', 'jour', 'heure_debut')
    list_editable = ('heure_debut', 'heure_fin', 'ordre')

    @admin.display(description='Jour')
    def jour_display(self, obj):
        return obj.get_jour_display()


@admin.register(EmploiDuTemps)
class EmploiDuTempsAdmin(admin.ModelAdmin):
    list_display = (
        'classe', 'matiere', 'enseignant',
        'creneau', 'salle', 'annee_scolaire',
    )
    list_filter = ('annee_scolaire', 'classe', 'matiere', 'enseignant')
    search_fields = (
        'classe__nom', 'matiere__nom', 'matiere__code',
        'enseignant__first_name', 'enseignant__last_name', 'salle',
    )
    raw_id_fields = ('classe', 'matiere', 'enseignant', 'creneau')
    list_editable = ('salle',)


@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):
    list_display = (
        'titre', 'type', 'date_debut', 'date_fin',
        'concerne_tous',
    )
    list_filter = ('type', 'concerne_tous')
    search_fields = ('titre', 'description')
    filter_horizontal = ('classes_concernees',)
    ordering = ('-date_debut',)
