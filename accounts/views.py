"""Views for the accounts app."""

from rest_framework import generics, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from .models import ParentProfile, TeacherProfile, RolePermission
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    ChangePasswordSerializer,
    ProfileSerializer,
    ParentProfileCreateSerializer,
    ParentProfileSerializer,
    TeacherProfileCreateSerializer,
    TeacherProfileSerializer,
    RolePermissionSerializer,
    RolePermissionBulkUpdateSerializer,
)
from .permissions import IsRole

User = get_user_model()


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom serializer that accepts email OR username."""

    username_field = 'username'

    def validate(self, attrs):
        # Allow login with email or username
        email_or_username = attrs.get('username', '')
        password = attrs.get('password', '')

        # If email-like input, find the username
        if '@' in email_or_username:
            try:
                user = User.objects.get(email=email_or_username)
                attrs['username'] = user.username
            except User.DoesNotExist:
                pass

        return super().validate(attrs)


class EmailTokenObtainPairView(TokenObtainPairView):
    """Custom login view that accepts email or username."""
    serializer_class = EmailTokenObtainPairSerializer


class RegisterView(generics.CreateAPIView):
    """API view for user registration."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {
                'message': 'Utilisateur créé avec succès.',
                'user': UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ProfileView(generics.RetrieveUpdateAPIView):
    """API view for retrieving and updating the current user's profile."""

    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class ChangePasswordView(generics.UpdateAPIView):
    """API view for changing the authenticated user's password."""

    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'message': 'Mot de passe modifié avec succès.'},
            status=status.HTTP_200_OK,
        )


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for managing users (admin only)."""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    filterset_fields = ['role', 'is_active', 'sexe']
    search_fields = [
        'username', 'first_name', 'last_name', 'email', 'matricule',
    ]
    ordering_fields = ['username', 'role', 'created_at', 'last_name']

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        if self.action in ['list', 'destroy']:
            return [IsAuthenticated(), IsRole(allowed_roles=['super_admin', 'directeur', 'secretaire'])]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='me')
    def current_user(self, request):
        """Return the current authenticated user's data."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


class TeacherProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for managing teacher profiles."""

    queryset = TeacherProfile.objects.select_related('user').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return TeacherProfileCreateSerializer
        return TeacherProfileSerializer

    filterset_fields = ['grade', 'specialite']
    search_fields = ['user__first_name', 'user__last_name', 'user__matricule']
    ordering_fields = ['created_at', 'date_embauche']


class ParentProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for managing parent-student links."""

    queryset = ParentProfile.objects.select_related('parent', 'eleve').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ParentProfileCreateSerializer
        return ParentProfileSerializer

    filterset_fields = ['parent', 'eleve', 'relation']
    search_fields = [
        'parent__first_name', 'parent__last_name',
        'eleve__first_name', 'eleve__last_name',
    ]


class UserPermissionsView(generics.RetrieveAPIView):
    """Vue qui retourne les permissions de l'utilisateur connecté."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        permissions = RolePermission.get_user_permissions(user)
        allowed_modules = RolePermission.get_allowed_modules(user.role)
        return Response({
            'role': user.role,
            'permissions': permissions,
            'allowed_modules': allowed_modules,
        })


class RolePermissionViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des permissions par l'administrateur.
    Seul le super_admin peut modifier les permissions.
    """

    queryset = RolePermission.objects.all()
    serializer_class = RolePermissionSerializer
    filterset_fields = ['role', 'module']
    search_fields = ['role', 'module']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsRole(allowed_roles=['super_admin'])]

    @action(detail=False, methods=['get'], url_path='modules')
    def list_modules(self, request):
        """Retourne la liste de tous les modules disponibles."""
        modules = RolePermission.get_all_modules()
        return Response(modules)

    @action(detail=False, methods=['get'], url_path='roles')
    def list_roles(self, request):
        """Retourne la liste de tous les rôles."""
        roles = [{'code': code, 'label': label} for code, label in User.Roles.choices]
        return Response(roles)

    @action(detail=False, methods=['post'], url_path='bulk-update')
    def bulk_update(self, request):
        """Mise à jour en masse des permissions."""
        serializer = RolePermissionBulkUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        results = serializer.save()
        return Response({
            'message': 'Permissions mises à jour avec succès.',
            'permissions': results,
        })

    @action(detail=False, methods=['post'], url_path='init-defaults')
    def init_defaults(self, request):
        """Réinitialise les permissions par défaut."""
        RolePermission.init_default_permissions()
        all_perms = self.get_queryset()
        serializer = self.get_serializer(all_perms, many=True)
        return Response({
            'message': 'Permissions par défaut réinitialisées avec succès.',
            'permissions': serializer.data,
        })

    @action(detail=False, methods=['get'], url_path='matrix')
    def permission_matrix(self, request):
        """Retourne la matrice complète des permissions (rôles x modules)."""
        modules = RolePermission.get_all_modules()
        roles = [{'code': code, 'label': label} for code, label in User.Roles.choices]
        perms = RolePermission.objects.all()

        matrix = {}
        for role in roles:
            matrix[role['code']] = {
                'label': role['label'],
                'modules': {}
            }
            for mod in modules:
                try:
                    perm = perms.get(role=role['code'], module=mod['code'])
                    matrix[role['code']]['modules'][mod['code']] = {
                        'can_view': perm.can_view,
                        'can_create': perm.can_create,
                        'can_edit': perm.can_edit,
                        'can_delete': perm.can_delete,
                    }
                except RolePermission.DoesNotExist:
                    matrix[role['code']]['modules'][mod['code']] = {
                        'can_view': False,
                        'can_create': False,
                        'can_edit': False,
                        'can_delete': False,
                    }

        return Response({
            'roles': roles,
            'modules': modules,
            'matrix': matrix,
        })
