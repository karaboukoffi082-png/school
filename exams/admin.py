from django.contrib import admin

from .models import Examen, PlanExamen, Deliberation, PVExamen


@admin.register(Examen)
class ExamenAdmin(admin.ModelAdmin):
    list_display = (
        'titre', 'type', 'date_debut', 'date_fin',
        'annee_scolaire', 'statut',
    )
    list_filter = ('statut', 'type', 'annee_scolaire')
    search_fields = ('titre', 'type')
    ordering = ('-date_debut',)
    list_editable = ('statut',)


class PlanExamenInline(admin.TabularInline):
    model = PlanExamen
    extra = 0
    raw_id_fields = ('matiere', 'classe')


@admin.register(PlanExamen)
class PlanExamenAdmin(admin.ModelAdmin):
    list_display = (
        'examen', 'matiere', 'classe',
        'date', 'heure_debut', 'duree', 'salle',
    )
    list_filter = ('examen', 'date', 'matiere', 'classe')
    search_fields = ('matiere__nom', 'classe__nom', 'salle')
    raw_id_fields = ('examen', 'matiere', 'classe')
    list_editable = ('duree', 'salle')


@admin.register(Deliberation)
class DeliberationAdmin(admin.ModelAdmin):
    list_display = (
        'examen', 'classe', 'date', 'jury',
    )
    list_filter = ('date', 'examen', 'classe')
    search_fields = ('examen__titre', 'classe__nom', 'jury', 'observations')
    raw_id_fields = ('examen', 'classe')


@admin.register(PVExamen)
class PVExamenAdmin(admin.ModelAdmin):
    list_display = ('deliberation', 'date_generation')
    list_filter = ('date_generation',)
    raw_id_fields = ('deliberation',)
    readonly_fields = ('date_generation',)
