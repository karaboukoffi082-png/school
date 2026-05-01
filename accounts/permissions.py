"""Custom permission classes for role-based access control."""

from rest_framework.permissions import BasePermission


class IsRole(BasePermission):
    """
    Permission class that checks if the authenticated user has one of the allowed roles.
    Usage in ViewSet: permission_classes = [IsAuthenticated, IsRole]
    Then override get_permissions or use allowed_roles class attribute.
    """

    def __init__(self, allowed_roles=None):
        super().__init__()
        self.allowed_roles = allowed_roles or []

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if not self.allowed_roles:
            return True
        return request.user.role in self.allowed_roles


class IsSuperAdmin(BasePermission):
    """Allows access only to super_admin users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'super_admin'
        )


class IsDirecteur(BasePermission):
    """Allows access only to directeur users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'directeur'
        )


class IsEnseignant(BasePermission):
    """Allows access only to enseignant users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'enseignant'
        )


class IsEleve(BasePermission):
    """Allows access only to eleve users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'eleve'
        )


class IsParent(BasePermission):
    """Allows access only to parent users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'parent'
        )


class IsAdminStaff(BasePermission):
    """Allows access to super_admin, directeur, and censeur."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role in ['super_admin', 'directeur', 'censeur']
