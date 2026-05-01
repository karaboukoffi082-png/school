"""Serializers for the documents app."""

from rest_framework import serializers
from .models import TypeDocument, Document


class TypeDocumentSerializer(serializers.ModelSerializer):
    """Serializer for TypeDocument."""

    class Meta:
        model = TypeDocument
        fields = '__all__'


class DocumentSerializer(serializers.ModelSerializer):
    """Serializer for Document."""

    type_nom = serializers.CharField(source='type.get_nom_display', read_only=True)
    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    cree_par_nom = serializers.SerializerMethodField()
    fichier_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = '__all__'
        read_only_fields = ['date_creation']

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_cree_par_nom(self, obj):
        if obj.cree_par:
            return obj.cree_par.get_full_name()
        return None

    def get_fichier_url(self, obj):
        if obj.fichier:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.fichier.url)
        return None


class DocumentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating documents."""

    class Meta:
        model = Document
        fields = '__all__'
        read_only_fields = ['date_creation']

    def validate_fichier(self, value):
        """Validate file size (max 10MB)."""
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError(
                "Le fichier ne doit pas dépasser 10 Mo."
            )
        return value
