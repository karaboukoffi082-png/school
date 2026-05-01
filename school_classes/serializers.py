"""Serializers for the school_classes app."""

from rest_framework import serializers
from .models import Niveau, Serie, Classe, Inscription
from accounts.serializers import UserSerializer


class NiveauSerializer(serializers.ModelSerializer):
    """Serializer for Niveau."""

    classes_count = serializers.SerializerMethodField()

    class Meta:
        model = Niveau
        fields = '__all__'

    def get_classes_count(self, obj):
        return obj.classes.count()


class SerieSerializer(serializers.ModelSerializer):
    """Serializer for Serie."""

    class Meta:
        model = Serie
        fields = '__all__'


class ClasseSerializer(serializers.ModelSerializer):
    """Serializer for Classe with related info."""

    niveau_nom = serializers.CharField(source='niveau.nom', read_only=True)
    serie_nom = serializers.CharField(
        source='serie.nom', read_only=True, default=None,
    )
    professeur_principal_name = serializers.SerializerMethodField()
    effectif_actuel = serializers.SerializerMethodField()

    class Meta:
        model = Classe
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_professeur_principal_name(self, obj):
        if obj.professeur_principal:
            return obj.professeur_principal.get_full_name()
        return None

    def get_effectif_actuel(self, obj):
        return obj.inscriptions.filter(statut='actif').count()


class ClasseListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for classe listings."""

    niveau_nom = serializers.CharField(source='niveau.nom', read_only=True)
    serie_nom = serializers.CharField(
        source='serie.nom', read_only=True, default=None,
    )
    effectif_actuel = serializers.SerializerMethodField()

    class Meta:
        model = Classe
        fields = [
            'id', 'nom', 'niveau', 'niveau_nom', 'serie', 'serie_nom',
            'salle', 'annee_scolaire', 'capacite', 'effectif',
            'professeur_principal', 'effectif_actuel',
        ]

    def get_effectif_actuel(self, obj):
        return obj.inscriptions.filter(statut='actif').count()


class InscriptionSerializer(serializers.ModelSerializer):
    """Serializer for Inscription."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(
        source='eleve.matricule', read_only=True,
    )
    classe_nom = serializers.SerializerMethodField()

    class Meta:
        model = Inscription
        fields = '__all__'
        read_only_fields = ['date_inscription']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_classe_nom(self, obj):
        return str(obj.classe)


class InscriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating inscriptions."""

    class Meta:
        model = Inscription
        fields = '__all__'
        read_only_fields = ['date_inscription']
