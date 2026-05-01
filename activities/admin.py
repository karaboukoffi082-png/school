from django.contrib import admin

from .models import TypeActivite, Activite, Participation


@admin.register(TypeActivite)
class TypeActiviteAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)
    ordering = ('nom',)


class ParticipationInline(admin.TabularInline):
    model = Participation
    extra = 0
    raw_id_fields = ('eleve',)
    readonly_fields = ('date_inscription',)


@admin.register(Activite)
class ActiviteAdmin(admin.ModelAdmin):
    list_display = (
        'titre', 'type', 'date_debut', 'date_fin',
        'lieu', 'organisateur', 'annee_scolaire',
    )
    list_filter = ('type', 'annee_scolaire')
    search_fields = ('titre', 'description', 'lieu')
    raw_id_fields = ('type', 'organisateur')
    inlines = [ParticipationInline]
    ordering = ('-date_debut',)


@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    list_display = (
        'activite', 'eleve', 'role', 'date_inscription',
    )
    list_filter = ('activite',)
    search_fields = (
        'eleve__first_name', 'eleve__last_name',
        'eleve__matricule', 'role',
    )
    raw_id_fields = ('activite', 'eleve')
    readonly_fields = ('date_inscription',)
