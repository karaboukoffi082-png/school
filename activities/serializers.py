"""Serializers for the activities app."""

from rest_framework import serializers
from .models import TypeActivite, Activite, Participation


class TypeActiviteSerializer(serializers.ModelSerializer):
    """Serializer for TypeActivite."""

    class Meta:
        model = TypeActivite
        fields = '__all__'


class ActiviteSerializer(serializers.ModelSerializer):
    """Serializer for Activite."""

    type_nom = serializers.CharField(source='type.get_nom_display', read_only=True)
    organisateur_nom = serializers.SerializerMethodField()
    participants_count = serializers.SerializerMethodField()

    class Meta:
        model = Activite
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_organisateur_nom(self, obj):
        if obj.organisateur:
            return obj.organisateur.get_full_name()
        return None

    def get_participants_count(self, obj):
        return obj.participations.count()


class ActiviteCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating activities."""

    class Meta:
        model = Activite
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class ParticipationSerializer(serializers.ModelSerializer):
    """Serializer for Participation."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    activite_titre = serializers.CharField(source='activite.titre', read_only=True)

    class Meta:
        model = Participation
        fields = '__all__'
        read_only_fields = ['date_inscription']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()


class ParticipationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating participations."""

    class Meta:
        model = Participation
        fields = '__all__'
        read_only_fields = ['date_inscription']
