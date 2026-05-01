"""Serializers for the finance app."""

from rest_framework import serializers
from .models import TypeFrais, Frais, Paiement, RappelPaiement


class TypeFraisSerializer(serializers.ModelSerializer):
    """Serializer for TypeFrais."""

    class Meta:
        model = TypeFrais
        fields = '__all__'


class FraisSerializer(serializers.ModelSerializer):
    """Serializer for Frais."""

    type_nom = serializers.CharField(source='type.get_nom_display', read_only=True)

    class Meta:
        model = Frais
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class FraisCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating frais."""

    class Meta:
        model = Frais
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class PaiementSerializer(serializers.ModelSerializer):
    """Serializer for Paiement."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    frais_nom = serializers.SerializerMethodField()
    frais_montant = serializers.DecimalField(
        source='frais.montant', max_digits=10, decimal_places=2, read_only=True,
    )
    mode_display = serializers.CharField(source='get_mode_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    caissier_nom = serializers.SerializerMethodField()

    class Meta:
        model = Paiement
        fields = '__all__'
        read_only_fields = [
            'recu_numero', 'date_paiement', 'created_at', 'updated_at',
        ]

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_frais_nom(self, obj):
        return obj.frais.get_type_display()

    def get_caissier_nom(self, obj):
        if obj.caissier:
            return obj.caissier.get_full_name()
        return None


class PaiementCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payments."""

    class Meta:
        model = Paiement
        fields = '__all__'
        read_only_fields = [
            'recu_numero', 'date_paiement', 'created_at', 'updated_at',
        ]


class RappelPaiementSerializer(serializers.ModelSerializer):
    """Serializer for RappelPaiement."""

    eleve_nom = serializers.SerializerMethodField()
    frais_nom = serializers.SerializerMethodField()
    canal_display = serializers.CharField(source='get_canal_display', read_only=True)

    class Meta:
        model = RappelPaiement
        fields = '__all__'

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_frais_nom(self, obj):
        return obj.frais.get_type_display()


class RappelPaiementCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payment reminders."""

    class Meta:
        model = RappelPaiement
        fields = '__all__'
