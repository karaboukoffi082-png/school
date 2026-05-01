from django.contrib import admin

from .models import TypeNotification, Notification, MessageContact


@admin.register(TypeNotification)
class TypeNotificationAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)
    ordering = ('nom',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'titre', 'destinataire', 'type',
        'canal', 'date_envoi', 'lu',
    )
    list_filter = ('type', 'canal', 'lu', 'date_envoi')
    search_fields = (
        'titre', 'message',
        'destinataire__first_name', 'destinataire__last_name',
    )
    raw_id_fields = ('destinataire', 'type')
    list_editable = ('lu',)
    ordering = ('-date_envoi',)
    date_hierarchy = 'date_envoi'


@admin.register(MessageContact)
class MessageContactAdmin(admin.ModelAdmin):
    list_display = (
        'sujet', 'expediteur', 'destinataire',
        'date_envoi', 'lu', 'parent_reponse',
    )
    list_filter = ('lu', 'date_envoi')
    search_fields = (
        'sujet', 'contenu',
        'expediteur__first_name', 'expediteur__last_name',
        'destinataire__first_name', 'destinataire__last_name',
    )
    raw_id_fields = ('expediteur', 'destinataire', 'parent_reponse')
    list_editable = ('lu',)
    ordering = ('-date_envoi',)
    date_hierarchy = 'date_envoi'
