"""Serializers for the discipline app."""

from rest_framework import serializers
from .models import TypeSanction, Sanction


class TypeSanctionSerializer(serializers.ModelSerializer):
    """Serializer for TypeSanction."""

    nom_display = serializers.CharField(source='get_nom_display', read_only=True)

    class Meta:
        model = TypeSanction
        fields = '__all__'


class SanctionSerializer(serializers.ModelSerializer):
    """Serializer for Sanction."""

    type_nom = serializers.CharField(source='type.get_nom_display', read_only=True)
    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    enseignant_nom = serializers.SerializerMethodField()

    class Meta:
        model = Sanction
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_enseignant_nom(self, obj):
        if obj.enseignant:
            return obj.enseignant.get_full_name()
        return None


class SanctionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating sanctions."""

    class Meta:
        model = Sanction
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']
