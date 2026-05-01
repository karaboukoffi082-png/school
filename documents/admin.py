from django.contrib import admin

from .models import TypeDocument, Document


@admin.register(TypeDocument)
class TypeDocumentAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)
    ordering = ('nom',)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = (
        'titre', 'eleve', 'type', 'fichier',
        'date_creation', 'cree_par', 'valide_jusqua',
    )
    list_filter = ('type', 'date_creation')
    search_fields = (
        'titre', 'eleve__first_name', 'eleve__last_name',
        'eleve__matricule',
    )
    raw_id_fields = ('eleve', 'type', 'cree_par')
    date_hierarchy = 'date_creation'
    ordering = ('-date_creation',)
