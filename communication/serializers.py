"""Serializers for communication module."""

from rest_framework import serializers
from .models import Notification, MessageContact
from accounts.serializers import UserSerializer


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer pour les notifications."""

    class Meta:
        model = Notification
        fields = [
            'id', 'type_notification', 'titre', 'description',
            'lue', 'date_creation', 'date_lecture', 'lien'
        ]
        read_only_fields = ['date_creation', 'date_lecture']


class MessageContactSerializer(serializers.ModelSerializer):
    """Serializer pour les messages de contact."""

    expediteur_nom = serializers.CharField(
        source='expediteur.get_full_name',
        read_only=True
    )
    destinataire_nom = serializers.CharField(
        source='destinataire.get_full_name',
        read_only=True
    )

    class Meta:
        model = MessageContact
        fields = [
            'id', 'sujet', 'contenu', 'date_envoi',
            'lu', 'parent_reponse', 'expediteur', 'expediteur_nom',
            'destinataire', 'destinataire_nom'
        ]
        read_only_fields = ['date_envoi', 'expediteur']
