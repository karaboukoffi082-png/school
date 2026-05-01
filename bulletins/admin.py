from django.contrib import admin

from .models import TypeBulletin, BulletinTemplate, Bulletin, DetailBulletin


@admin.register(TypeBulletin)
class TypeBulletinAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)
    ordering = ('nom',)


class DetailBulletinInline(admin.TabularInline):
    model = DetailBulletin
    extra = 1
    readonly_fields = ('note_coefficientnee',)
    raw_id_fields = ('matiere', 'enseignant', 'type_evaluation')


@admin.register(BulletinTemplate)
class BulletinTemplateAdmin(admin.ModelAdmin):
    list_display = ('nom', 'style', 'est_defaut', 'font_size', 'orientation', 'created_by', 'created_at')
    list_filter = ('style', 'est_defaut', 'orientation', 'font_size')
    search_fields = ('nom', 'description')
    list_editable = ('est_defaut',)
    fieldsets = (
        ('Informations', {
            'fields': ('nom', 'style', 'description', 'est_defaut', 'created_by')
        }),
        ('Couleurs', {
            'fields': (
                'entete_bg_color', 'entete_text_color',
                'accent_color',
                'table_header_bg', 'table_header_text',
                'table_border_color', 'alt_row_color',
                'footer_bg_color', 'footer_text_color',
            )
        }),
        ('Affichage', {
            'fields': (
                'show_logo', 'show_moyenne_classe', 'show_appreciation',
                'show_conseil_classe', 'show_signature', 'show_rang',
                'font_size', 'orientation',
            )
        }),
    )


@admin.register(Bulletin)
class BulletinAdmin(admin.ModelAdmin):
    list_display = (
        'eleve', 'classe', 'type', 'periode', 'annee_scolaire',
        'moyenne_generale', 'rang', 'mention', 'signature_direction',
        'template',
    )
    list_filter = ('type', 'periode', 'annee_scolaire', 'signature_direction', 'template')
    search_fields = ('eleve__first_name', 'eleve__last_name', 'eleve__matricule', 'classe__nom')
    raw_id_fields = ('eleve', 'classe', 'type', 'template')
    inlines = [DetailBulletinInline]
    fieldsets = (
        ('Eleve & Classe', {
            'fields': ('eleve', 'classe', 'annee_scolaire', 'effectif_classe')
        }),
        ('Bulletin', {
            'fields': ('type', 'periode', 'template', 'moyenne_generale', 'rang', 'mention')
        }),
        ('Evaluations', {
            'fields': ('appreciation_generale', 'conseil_classe', 'decision_conseil')
        }),
        ('Validation', {
            'fields': ('signature_direction',)
        }),
    )


@admin.register(DetailBulletin)
class DetailBulletinAdmin(admin.ModelAdmin):
    list_display = ('bulletin', 'matiere', 'enseignant', 'note', 'note_max', 'coefficient', 'note_coefficientnee')
    list_filter = ('type_evaluation',)
    search_fields = ('matiere__nom', 'bulletin__eleve__first_name', 'bulletin__eleve__last_name')
    raw_id_fields = ('bulletin', 'matiere', 'enseignant', 'type_evaluation')
