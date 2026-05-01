"""Role-checking decorators and utilities for the smart_school project."""

from functools import wraps
from django.http import JsonResponse


def role_required(*allowed_roles):
    """
    Decorator for function-based views that restricts access by user role.
    Usage:
        @role_required('directeur', 'censeur')
        def my_view(request):
            ...
    """

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse(
                    {'error': 'Authentification requise.'},
                    status=401,
                )
            if request.user.role not in allowed_roles:
                return JsonResponse(
                    {'error': 'Accès non autorisé pour ce rôle.'},
                    status=403,
                )
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def admin_required(view_func):
    """Decorator that requires super_admin role."""
    return role_required('super_admin')(view_func)


def directeur_required(view_func):
    """Decorator that requires directeur role."""
    return role_required('directeur')(view_func)


def enseignant_required(view_func):
    """Decorator that requires enseignant role."""
    return role_required('enseignant')(view_func)


def eleve_or_parent_required(view_func):
    """Decorator that requires eleve or parent role."""
    return role_required('eleve', 'parent')(view_func)


def staff_required(view_func):
    """Decorator that requires any administrative role."""
    return role_required(
        'super_admin', 'directeur', 'censeur',
        'surveillant', 'comptable', 'secretaire',
    )(view_func)
