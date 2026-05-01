"""Context processor pour injecter les permissions dans tous les templates."""

from accounts.models import RolePermission


def permissions_context(request):
    """
    Injecte les permissions de l'utilisateur connecté dans le contexte
    de tous les templates.
    """
    if not request.user or not request.user.is_authenticated:
        return {
            'user_permissions': {},
            'allowed_modules': [],
            'is_super_admin': False,
        }

    is_super_admin = request.user.role == 'super_admin'
    user_permissions = RolePermission.get_user_permissions(request.user)
    allowed_modules = RolePermission.get_allowed_modules(request.user.role)

    return {
        'user_permissions': user_permissions,
        'allowed_modules': allowed_modules,
        'is_super_admin': is_super_admin,
    }
