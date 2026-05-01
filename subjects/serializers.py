"""Serializers for the subjects app."""

from rest_framework import serializers
from .models import Matiere, Affectation


class MatiereSerializer(serializers.ModelSerializer):
    """Serializer for Matiere."""

    class Meta:
        model = Matiere
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class MatiereListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for matière listings."""

    affectations_count = serializers.SerializerMethodField()

    class Meta:
        model = Matiere
        fields = [
            'id', 'nom', 'code', 'coefficient',
            'annee_scolaire', 'affectations_count',
        ]

    def get_affectations_count(self, obj):
        return obj.affectations.count()


class AffectationSerializer(serializers.ModelSerializer):
    """Serializer for Affectation."""

    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    matiere_code = serializers.CharField(source='matiere.code', read_only=True)
    enseignant_nom = serializers.SerializerMethodField()
    classe_nom = serializers.SerializerMethodField()

    class Meta:
        model = Affectation
        fields = '__all__'
        read_only_fields = ['created_at']

    def get_enseignant_nom(self, obj):
        return obj.enseignant.get_full_name()

    def get_classe_nom(self, obj):
        return str(obj.classe)


class AffectationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating affectations."""

    class Meta:
        model = Affectation
        fields = '__all__'
        read_only_fields = ['created_at']
