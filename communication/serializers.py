"""Serializers for the communication app."""

from rest_framework import serializers
from .models import TypeNotification, Notification, MessageContact


class TypeNotificationSerializer(serializers.ModelSerializer):
    """Serializer for TypeNotification."""

    class Meta:
        model = TypeNotification
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification."""

    type_nom = serializers.CharField(source='type.get_nom_display', read_only=True)
    destinataire_nom = serializers.SerializerMethodField()
    canal_display = serializers.CharField(source='get_canal_display', read_only=True)

    class Meta:
        model = Notification
        fields = '__all__'

    def get_destinataire_nom(self, obj):
        return obj.destinataire.get_full_name()


class NotificationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating notifications."""

    class Meta:
        model = Notification
        fields = '__all__'


class MessageContactSerializer(serializers.ModelSerializer):
    """Serializer for MessageContact."""

    expediteur_nom = serializers.SerializerMethodField()
    destinataire_nom = serializers.SerializerMethodField()
    reponses = serializers.SerializerMethodField()

    class Meta:
        model = MessageContact
        fields = '__all__'

    def get_expediteur_nom(self, obj):
        return obj.expediteur.get_full_name()

    def get_destinataire_nom(self, obj):
        return obj.destinataire.get_full_name()

    def get_reponses(self, obj):
        # Only load direct replies (1 level deep)
        replies = obj.reponses.select_related(
            'expediteur', 'destinataire',
        ).all()
        return MessageContactLightSerializer(replies, many=True).data


class MessageContactLightSerializer(serializers.ModelSerializer):
    """Lightweight serializer for message replies."""

    expediteur_nom = serializers.SerializerMethodField()
    destinataire_nom = serializers.SerializerMethodField()

    class Meta:
        model = MessageContact
        fields = [
            'id', 'expediteur', 'expediteur_nom', 'destinataire',
            'destinataire_nom', 'sujet', 'contenu', 'date_envoi', 'lu',
        ]

    def get_expediteur_nom(self, obj):
        return obj.expediteur.get_full_name()

    def get_destinataire_nom(self, obj):
        return obj.destinataire.get_full_name()


class MessageContactCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating messages."""

    class Meta:
        model = MessageContact
        fields = '__all__'
