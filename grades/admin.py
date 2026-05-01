from django.contrib import admin

from .models import TypeEvaluation, Evaluation, Note


@admin.register(TypeEvaluation)
class TypeEvaluationAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)
    ordering = ('nom',)


class NoteInline(admin.TabularInline):
    model = Note
    extra = 0
    raw_id_fields = ('eleve',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = (
        'titre', 'matiere', 'classe', 'enseignant',
        'type', 'date', 'trimestre', 'bareme', 'annee_scolaire',
    )
    list_filter = ('type', 'trimestre', 'annee_scolaire', 'classe', 'matiere')
    search_fields = (
        'titre', 'matiere__nom', 'classe__nom',
        'enseignant__first_name', 'enseignant__last_name',
    )
    raw_id_fields = ('matiere', 'classe', 'enseignant', 'type')
    inlines = [NoteInline]
    list_editable = ('bareme', 'trimestre')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = (
        'eleve', 'evaluation', 'valeur',
        'appreciation',
    )
    list_filter = ('evaluation',)
    search_fields = (
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
    )
    raw_id_fields = ('eleve', 'evaluation')
    list_editable = ('valeur',)
