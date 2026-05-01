"""Serializers for the accounts app."""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from .models import ParentProfile, TeacherProfile, RolePermission

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'},
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
    )

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'role', 'phone', 'matricule',
            'date_naissance', 'sexe', 'nationalite', 'adresse',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        if attrs.get('password') != attrs.pop('password_confirm'):
            raise serializers.ValidationError(
                {"password": "Les mots de passe ne correspondent pas."}
            )
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer for displaying user information."""

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'phone', 'matricule', 'photo', 'adresse',
            'date_naissance', 'sexe', 'nationalite',
            'is_active', 'date_joined', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'date_joined', 'created_at', 'updated_at',
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change."""

    old_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
    )
    new_password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'},
    )
    new_password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
    )

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError(
                "L'ancien mot de passe est incorrect."
            )
        return value

    def validate(self, attrs):
        if attrs.get('new_password') != attrs.get('new_password_confirm'):
            raise serializers.ValidationError(
                {"new_password": "Les mots de passe ne correspondent pas."}
            )
        return attrs

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class ProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile with related data."""

    teacher_profile = serializers.SerializerMethodField()
    parent_profiles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'phone', 'matricule', 'photo', 'adresse',
            'date_naissance', 'sexe', 'nationalite',
            'is_active', 'created_at', 'updated_at',
            'teacher_profile', 'parent_profiles',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_teacher_profile(self, obj):
        try:
            profile = obj.teacher_profile
            return TeacherProfileSerializer(profile).data
        except TeacherProfile.DoesNotExist:
            return None

    def get_parent_profiles(self, obj):
        profiles = obj.parent_profiles.all()
        return ParentProfileSerializer(profiles, many=True).data

    def update(self, instance, validated_data):
        # Handle nested teacher_profile update
        teacher_profile_data = validated_data.pop('teacher_profile', None)
        if teacher_profile_data:
            try:
                teacher_profile = instance.teacher_profile
                for attr, value in teacher_profile_data.items():
                    setattr(teacher_profile, attr, value)
                teacher_profile.save()
            except TeacherProfile.DoesNotExist:
                TeacherProfile.objects.create(
                    user=instance, **teacher_profile_data
                )
        return super().update(instance, validated_data)


class TeacherProfileSerializer(serializers.ModelSerializer):
    """Serializer for teacher profile."""

    user = UserSerializer(read_only=True)

    class Meta:
        model = TeacherProfile
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class ParentProfileSerializer(serializers.ModelSerializer):
    """Serializer for parent profile."""

    parent = UserSerializer(read_only=True)
    eleve = UserSerializer(read_only=True)

    class Meta:
        model = ParentProfile
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class ParentProfileCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating parent-student links."""

    class Meta:
        model = ParentProfile
        fields = '__all__'


class TeacherProfileCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating teacher profiles."""

    class Meta:
        model = TeacherProfile
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']


class RolePermissionSerializer(serializers.ModelSerializer):
    """Serializer pour les permissions de rôle."""

    role_label = serializers.CharField(source='get_role_display', read_only=True)
    module_label = serializers.CharField(source='get_module_display', read_only=True)

    class Meta:
        model = RolePermission
        fields = [
            'id', 'role', 'role_label', 'module', 'module_label',
            'can_view', 'can_create', 'can_edit', 'can_delete',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        """Le super_admin garde toujours tous les droits."""
        if attrs.get('role') == 'super_admin':
            for perm in ['can_view', 'can_create', 'can_edit', 'can_delete']:
                attrs[perm] = True
        return attrs


class RolePermissionBulkUpdateSerializer(serializers.Serializer):
    """Serializer pour la mise à jour en masse des permissions."""

    permissions = serializers.ListField(
        child=serializers.DictField(),
        help_text='Liste des permissions à mettre à jour',
    )

    def validate_permissions(self, value):
        valid_modules = [code for code, _ in RolePermission.MODULES]
        valid_roles = [code for code, _ in CustomUser.Roles.choices]
        valid_actions = ['can_view', 'can_create', 'can_edit', 'can_delete']

        for perm in value:
            if perm.get('role') not in valid_roles:
                raise serializers.ValidationError(
                    f"Rôle invalide: {perm.get('role')}"
                )
            if perm.get('module') not in valid_modules:
                raise serializers.ValidationError(
                    f"Module invalide: {perm.get('module')}"
                )
            for action in valid_actions:
                if action in perm and not isinstance(perm[action], bool):
                    raise serializers.ValidationError(
                        f"{action} doit être un booléen"
                    )
        return value

    def save(self):
        from django.db import transaction
        with transaction.atomic():
            results = []
            for perm_data in self.validated_data['permissions']:
                role = perm_data['role']
                module = perm_data['module']

                # Le super_admin garde toujours tous les droits
                if role == 'super_admin':
                    perm_data['can_view'] = True
                    perm_data['can_create'] = True
                    perm_data['can_edit'] = True
                    perm_data['can_delete'] = True

                update_fields = {}
                for action in ['can_view', 'can_create', 'can_edit', 'can_delete']:
                    if action in perm_data:
                        update_fields[action] = perm_data[action]

                obj, created = RolePermission.objects.update_or_create(
                    role=role,
                    module=module,
                    defaults=update_fields,
                )
                results.append(RolePermissionSerializer(obj).data)
            return results
