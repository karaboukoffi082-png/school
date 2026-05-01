"""Serializers for the timetable app."""

from rest_framework import serializers
from .models import CreneauHoraire, EmploiDuTemps, Evenement


class CreneauHoraireSerializer(serializers.ModelSerializer):
    """Serializer for CreneauHoraire."""

    jour_display = serializers.CharField(source='get_jour_display', read_only=True)

    class Meta:
        model = CreneauHoraire
        fields = '__all__'


class EmploiDuTempsSerializer(serializers.ModelSerializer):
    """Serializer for EmploiDuTemps."""

    classe_nom = serializers.SerializerMethodField()
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    matiere_code = serializers.CharField(source='matiere.code', read_only=True)
    enseignant_nom = serializers.SerializerMethodField()
    creneau_info = serializers.SerializerMethodField()

    class Meta:
        model = EmploiDuTemps
        fields = '__all__'

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_enseignant_nom(self, obj):
        return obj.enseignant.get_full_name()

    def get_creneau_info(self, obj):
        return {
            'jour': obj.creneau.get_jour_display(),
            'heure_debut': str(obj.creneau.heure_debut),
            'heure_fin': str(obj.creneau.heure_fin),
            'ordre': obj.creneau.ordre,
        }


class EmploiDuTempsCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating timetable entries."""

    class Meta:
        model = EmploiDuTemps
        fields = '__all__'


class EvenementSerializer(serializers.ModelSerializer):
    """Serializer for Evenement."""

    type_display = serializers.CharField(source='get_type_display', read_only=True)
    classes_concernees_details = serializers.SerializerMethodField()

    class Meta:
        model = Evenement
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_classes_concernees_details(self, obj):
        return [
            {'id': c.id, 'nom': str(c)}
            for c in obj.classes_concernees.all()
        ]


class EvenementCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating events."""

    class Meta:
        model = Evenement
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']
