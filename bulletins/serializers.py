"""Serializers for the bulletins app."""

from rest_framework import serializers
from .models import TypeBulletin, Bulletin, DetailBulletin, BulletinTemplate
from school_classes.models import Etablissement


class TypeBulletinSerializer(serializers.ModelSerializer):
    """Serializer for TypeBulletin."""

    class Meta:
        model = TypeBulletin
        fields = '__all__'


class BulletinTemplateSerializer(serializers.ModelSerializer):
    """Serializer for BulletinTemplate."""

    created_by_name = serializers.SerializerMethodField()
    style_display = serializers.CharField(source='get_style_display', read_only=True)

    class Meta:
        model = BulletinTemplate
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name() or obj.created_by.username
        return None


class BulletinTemplateCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating bulletin templates."""

    class Meta:
        model = BulletinTemplate
        exclude = ['created_at', 'updated_at']


class BulletinSerializer(serializers.ModelSerializer):
    """Serializer for Bulletin."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    eleve_photo = serializers.ImageField(source='eleve.photo', read_only=True)
    eleve_sexe = serializers.CharField(source='eleve.sexe', read_only=True)
    eleve_date_naissance = serializers.DateField(source='eleve.date_naissance', read_only=True)
    classe_nom = serializers.SerializerMethodField()
    type_nom = serializers.CharField(source='type.nom', read_only=True)
    template_nom = serializers.SerializerMethodField()
    template_data = BulletinTemplateSerializer(source='template', read_only=True)

    class Meta:
        model = Bulletin
        fields = '__all__'
        read_only_fields = [
            'date_emission', 'created_at', 'updated_at',
        ]

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_template_nom(self, obj):
        if obj.template:
            return obj.template.nom
        return 'Par défaut'


class BulletinCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating bulletins."""

    class Meta:
        model = Bulletin
        fields = '__all__'
        read_only_fields = [
            'date_emission', 'created_at', 'updated_at',
        ]


class DetailBulletinSerializer(serializers.ModelSerializer):
    """Serializer for DetailBulletin."""

    matiere_nom = serializers.CharField(source='matiere.nom', read_only=True)
    matiere_code = serializers.CharField(source='matiere.code', read_only=True)
    matiere_coefficient = serializers.IntegerField(source='matiere.coefficient', read_only=True)
    enseignant_nom = serializers.SerializerMethodField()
    type_evaluation_nom = serializers.CharField(source='type_evaluation.nom', read_only=True)

    class Meta:
        model = DetailBulletin
        fields = '__all__'

    def get_enseignant_nom(self, obj):
        if obj.enseignant:
            return obj.enseignant.get_full_name()
        return None


class DetailBulletinCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating bulletin details."""

    class Meta:
        model = DetailBulletin
        fields = '__all__'


class BulletinDetailFullSerializer(serializers.ModelSerializer):
    """Full serializer for bulletin with all details."""

    eleve_nom = serializers.SerializerMethodField()
    eleve_matricule = serializers.CharField(source='eleve.matricule', read_only=True)
    eleve_photo = serializers.ImageField(source='eleve.photo', read_only=True)
    eleve_sexe = serializers.CharField(source='eleve.sexe', read_only=True)
    eleve_date_naissance = serializers.DateField(source='eleve.date_naissance', read_only=True)
    eleve_nationalite = serializers.CharField(source='eleve.nationalite', read_only=True)
    classe_nom = serializers.SerializerMethodField()
    classe_prof_principal = serializers.SerializerMethodField()
    type_nom = serializers.CharField(source='type.nom', read_only=True)
    details = DetailBulletinSerializer(many=True, read_only=True)
    template_data = BulletinTemplateSerializer(source='template', read_only=True)

    class Meta:
        model = Bulletin
        fields = '__all__'

    def get_eleve_nom(self, obj):
        return obj.eleve.get_full_name()

    def get_classe_nom(self, obj):
        return str(obj.classe)

    def get_classe_prof_principal(self, obj):
        if obj.classe and obj.classe.professeur_principal:
            return obj.classe.professeur_principal.get_full_name()
        return None


class EtablissementSerializer(serializers.ModelSerializer):
    """Serializer for Etablissement settings."""

    logo_url = serializers.SerializerMethodField()

    class Meta:
        model = Etablissement
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_logo_url(self, obj):
        if obj.logo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.logo.url)
            return obj.logo.url
        return None
