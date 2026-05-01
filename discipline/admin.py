from django.contrib import admin

from .models import TypeSanction, Sanction


@admin.register(TypeSanction)
class TypeSanctionAdmin(admin.ModelAdmin):
    list_display = ('nom', 'gravite', 'description')
    list_filter = ('gravite',)
    search_fields = ('nom', 'description')
    ordering = ('gravite', 'nom')
    list_editable = ('gravite',)


@admin.register(Sanction)
class SanctionAdmin(admin.ModelAdmin):
    list_display = (
        'eleve', 'type', 'motif', 'date', 'gravite',
        'enseignant', 'parent_convoc',
    )
    list_filter = ('type', 'gravite', 'date', 'parent_convoc')
    search_fields = (
        'eleve__first_name', 'eleve__last_name', 'eleve__matricule',
        'motif', 'description',
    )
    raw_id_fields = ('eleve', 'type', 'enseignant')
    list_editable = ('gravite', 'parent_convoc')
    ordering = ('-date', '-gravite')
