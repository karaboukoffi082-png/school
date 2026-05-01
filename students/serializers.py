"""Serializers for the students app."""

from rest_framework import serializers
from .models import DossierScolaire, HistoriqueScolaire


class DossierScolaireSerializer(serializers.ModelSerializer):
    """Serializer for DossierScolaire."""

    eleve_info = serializers.SerializerMethodField()

    class Meta:
        model = DossierScolaire
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_eleve_info(self, obj):
        return {
            'id': obj.eleve.id,
            'full_name': obj.eleve.get_full_name(),
            'matricule': obj.eleve.matricule,
            'sexe': obj.eleve.sexe,
            'date_naissance': obj.eleve.date_naissance,
            'classe_actuelle': (
                obj.eleve.inscriptions.filter(statut='actif')
                .values_list('classe__nom', flat=True)
                .first()
            ),
        }


class HistoriqueScolaireSerializer(serializers.ModelSerializer):
    """Serializer for HistoriqueScolaire."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(
        source='eleve.matricule', read_only=True,
    )
    classe_nom = serializers.SerializerMethodField()
    decision_display = serializers.CharField(
        source='get_decision_display', read_only=True,
    )

    class Meta:
        model = HistoriqueScolaire
        fields = '__all__'
        read_only_fields = ['created_at']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_classe_nom(self, obj):
        return str(obj.classe)
