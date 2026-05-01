from django.contrib import admin

from .models import Niveau, Serie, Classe, Inscription, Etablissement


admin.site.register(Niveau)
admin.site.register(Serie)


class InscriptionInline(admin.TabularInline):
    model = Inscription
    extra = 0
    raw_id_fields = ('eleve',)


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ('nom', 'niveau', 'serie', 'annee_scolaire', 'capacite', 'effectif', 'salle', 'professeur_principal')
    list_filter = ('niveau', 'serie', 'annee_scolaire')
    search_fields = ('nom',)
    raw_id_fields = ('niveau', 'serie', 'professeur_principal')
    inlines = [InscriptionInline]


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ('eleve', 'classe', 'annee_scolaire', 'statut', 'date_inscription')
    list_filter = ('statut', 'annee_scolaire', 'classe')
    search_fields = ('eleve__first_name', 'eleve__last_name', 'eleve__matricule')
    raw_id_fields = ('eleve', 'classe')


@admin.register(Etablissement)
class EtablissementAdmin(admin.ModelAdmin):
    list_display = ('nom', 'ville', 'pays', 'telephone', 'email', 'annee_scolaire_courante')
    fieldsets = (
        ('Identite', {
            'fields': ('nom', 'slogan', 'logo', 'adresse', 'ville', 'pays', 'bp', 'telephone', 'email', 'site_web')
        }),
        ('Informations legales', {
            'fields': ('ifu', 'rccm')
        }),
        ('Direction', {
            'fields': ('directeur_nom', 'censeur_nom')
        }),
        ('Annee scolaire', {
            'fields': ('annee_scolaire_courante',)
        }),
        ('Apparence des bulletins', {
            'fields': (
                'entete_bg_color', 'entete_text_color',
                'accent_color', 'table_header_color', 'table_alt_row_color',
                'footer_bg_color', 'footer_text_color',
                'bulletin_font_size', 'bulletin_orientation',
            )
        }),
    )
