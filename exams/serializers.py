"""Serializers for the exams app."""

from rest_framework import serializers
from .models import Examen, PlanExamen, Deliberation, PVExamen


class ExamenSerializer(serializers.ModelSerializer):
    """Serializer for Examen."""

    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = Examen
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class PlanExamenSerializer(serializers.ModelSerializer):
    """Serializer for PlanExamen."""

    examen_titre = serializers.CharField(source='examen.titre', read_only=True)
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    classe_nom = serializers.SerializerMethodField()

    class Meta:
        model = PlanExamen
        fields = '__all__'

    def get_classe_nom(self, obj):
        return str(obj.classe)


class PlanExamenCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating exam plans."""

    class Meta:
        model = PlanExamen
        fields = '__all__'


class DeliberationSerializer(serializers.ModelSerializer):
    """Serializer for Deliberation."""

    examen_titre = serializers.CharField(source='examen.titre', read_only=True)
    classe_nom = serializers.SerializerMethodField()
    nombre_decisions = serializers.SerializerMethodField()

    class Meta:
        model = Deliberation
        fields = '__all__'
        read_only_fields = ['created_at']

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_nombre_decisions(self, obj):
        return len(obj.decisions) if isinstance(obj.decisions, dict) else 0


class DeliberationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating deliberations."""

    class Meta:
        model = Deliberation
        fields = '__all__'
        read_only_fields = ['created_at']


class PVExamenSerializer(serializers.ModelSerializer):
    """Serializer for PVExamen."""

    deliberation_info = serializers.SerializerMethodField()

    class Meta:
        model = PVExamen
        fields = '__all__'
        read_only_fields = ['date_generation']

    def get_deliberation_info(self, obj):
        return {
            'id': obj.deliberation.id,
            'examen': obj.deliberation.examen.titre,
            'classe': str(obj.deliberation.classe),
            'date': obj.deliberation.date,
        }
