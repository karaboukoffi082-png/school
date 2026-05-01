"""Serializers for the library_app."""

from rest_framework import serializers
from .models import Livre, Emprunt


class LivreSerializer(serializers.ModelSerializer):
    """Serializer for Livre."""

    en_stock = serializers.SerializerMethodField()

    class Meta:
        model = Livre
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_en_stock(self, obj):
        return obj.exemplaires_disponibles > 0


class LivreCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating books."""

    class Meta:
        model = Livre
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class EmpruntSerializer(serializers.ModelSerializer):
    """Serializer for Emprunt."""

    livre_titre = serializers.CharField(source='livre.titre', read_only=True)
    livre_auteur = serializers.CharField(source='livre.auteur', read_only=True)
    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = Emprunt
        fields = '__all__'
        read_only_fields = ['date_emprunt', 'created_at', 'updated_at']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()


class EmpruntCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating loans."""

    class Meta:
        model = Emprunt
        fields = '__all__'
        read_only_fields = ['date_emprunt', 'created_at', 'updated_at']
