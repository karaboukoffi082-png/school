from django.contrib import admin

from .models import Matiere, Affectation


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ('nom', 'code', 'coefficient', 'annee_scolaire')
    list_filter = ('annee_scolaire',)
    search_fields = ('nom', 'code')
    ordering = ('nom',)
    list_editable = ('coefficient',)


class AffectationInline(admin.TabularInline):
    model = Affectation
    extra = 0
    raw_id_fields = ('enseignant', 'classe')


@admin.register(Affectation)
class AffectationAdmin(admin.ModelAdmin):
    list_display = ('matiere', 'enseignant', 'classe', 'heures_hebdo', 'annee_scolaire')
    list_filter = ('annee_scolaire', 'classe')
    search_fields = (
        'matiere__nom', 'matiere__code',
        'enseignant__first_name', 'enseignant__last_name',
        'classe__nom',
    )
    raw_id_fields = ('matiere', 'enseignant', 'classe')
    list_editable = ('heures_hebdo',)
