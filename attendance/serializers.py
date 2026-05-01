"""Serializers for the attendance app."""

from rest_framework import serializers
from accounts.models import CustomUser
from school_classes.models import Classe
from .models import PresenceEleve, PresenceEnseignant


class PresenceEleveSerializer(serializers.ModelSerializer):
    """Serializer for student attendance."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    classe_nom = serializers.SerializerMethodField()
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    enseignant_nom = serializers.SerializerMethodField()

    class Meta:
        model = PresenceEleve
        fields = '__all__'
        read_only_fields = ['created_at']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_enseignant_nom(self, obj):
        if obj.enseignant:
            return obj.enseignant.get_full_name()
        return None


class PresenceEleveCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating student attendance records."""

    class Meta:
        model = PresenceEleve
        fields = '__all__'
        read_only_fields = ['created_at']


class PresenceEnseignantSerializer(serializers.ModelSerializer):
    """Serializer for teacher attendance."""

    enseignant_nom = serializers.SerializerMethodField()
    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True, default=None)
    classe_nom = serializers.SerializerMethodField()
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    remplacant_nom = serializers.SerializerMethodField()

    class Meta:
        model = PresenceEnseignant
        fields = '__all__'
        read_only_fields = ['created_at']

    def get_enseignant_nom(self, obj):
        return obj.enseignant.get_full_name()

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_remplacant_nom(self, obj):
        if obj.remplacant:
            return obj.remplacant.get_full_name()
        return None


class PresenceEnseignantCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating teacher attendance records."""

    class Meta:
        model = PresenceEnseignant
        fields = '__all__'
        read_only_fields = ['created_at']


class PresenceEleveBatchSerializer(serializers.Serializer):
    """Serializer for batch attendance creation."""

    classe = serializers.PrimaryKeyRelatedField(
        queryset=Classe.objects.none(),
    )
    date = serializers.DateField()
    enseignant = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.none(), allow_null=True,
    )
    presences = serializers.ListField(
        child=serializers.DictField(),
        help_text='List of {eleve_id, statut, motif, justifie}',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from school_classes.models import Classe
        from accounts.models import CustomUser
        self.fields['classe'].queryset = Classe.objects.all()
        self.fields['enseignant'].queryset = CustomUser.objects.all()
