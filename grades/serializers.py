"""Serializers for the grades app."""

from rest_framework import serializers
from .models import TypeEvaluation, Evaluation, Note


class TypeEvaluationSerializer(serializers.ModelSerializer):
    """Serializer for TypeEvaluation."""

    class Meta:
        model = TypeEvaluation
        fields = '__all__'


class EvaluationSerializer(serializers.ModelSerializer):
    """Serializer for Evaluation."""

    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    matiere_code = serializers.CharField(source='matiere.code', read_only=True)
    classe_nom = serializers.SerializerMethodField()
    enseignant_nom = serializers.SerializerMethodField()
    type_nom = serializers.CharField(source='type.nom', read_only=True)

    class Meta:
        model = Evaluation
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_enseignant_nom(self, obj):
        return obj.enseignant.get_full_name()


class EvaluationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for evaluation listings."""

    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    classe_nom = serializers.SerializerMethodField()
    type_nom = serializers.CharField(source='type.nom', read_only=True)
    notes_count = serializers.SerializerMethodField()

    class Meta:
        model = Evaluation
        fields = [
            'id', 'titre', 'matiere', 'matiere_nom', 'classe',
            'classe_nom', 'type', 'type_nom', 'date', 'trimestre',
            'bareme', 'annee_scolaire', 'notes_count',
        ]

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_notes_count(self, obj):
        return obj.notes.count()


class EvaluationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating evaluations."""

    class Meta:
        model = Evaluation
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class NoteSerializer(serializers.ModelSerializer):
    """Serializer for Note."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    evaluation_titre = serializers.CharField(source='evaluation.titre', read_only=True)
    matiere_nom = serializers.CharField(source='evaluation.matiere.nom', read_only=True)

    class Meta:
        model = Note
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()


class NoteCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating notes."""

    class Meta:
        model = Note
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class NoteBulkCreateSerializer(serializers.Serializer):
    """Serializer for bulk note creation."""

    evaluation = serializers.PrimaryKeyRelatedField(queryset=Evaluation.objects.all())
    notes = serializers.ListField(
        child=serializers.DictField(),
        help_text='List of {eleve_id, valeur, appreciation}',
    )


class ClasseMoyenneSerializer(serializers.Serializer):
    """Serializer for class average statistics."""

    matiere_id = serializers.IntegerField()
    matiere_nom = serializers.CharField()
    moyenne_classe = serializers.DecimalField(
        max_digits=5, decimal_places=2, allow_null=True,
    )
    note_min = serializers.DecimalField(
        max_digits=5, decimal_places=2, allow_null=True,
    )
    note_max = serializers.DecimalField(
        max_digits=5, decimal_places=2, allow_null=True,
    )
    nombre_notes = serializers.IntegerField()
