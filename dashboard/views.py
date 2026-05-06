"""Views for the dashboard app — aggregated statistics."""

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone

from .role_dashboards import DashboardDataProvider


class DashboardStatsView(APIView):
    """
    API view that returns personalized statistics based on user role.
    Each role gets a customized dashboard with only relevant data.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Return role-specific dashboard data."""
        provider = DashboardDataProvider(request.user)
        data = provider.get_dashboard_data()
        return Response(data)


class PermissionsView(APIView):
    """
    API view that returns user permissions.
    Used by frontend to show/hide buttons and menus.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Return user permissions for all modules."""
        from accounts.models import RolePermission
        
        permissions = RolePermission.get_user_permissions(request.user)
        allowed_modules = RolePermission.get_allowed_modules(request.user.role)
        
        return Response({
            'role': request.user.role,
            'permissions': permissions,
            'allowed_modules': allowed_modules,
            'all_modules': RolePermission.get_all_modules(),
        })
