"""Views for communication module - admin messages and notifications."""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
import django_filters

from .models import Notification, MessageContact
from accounts.models import RolePermission
from accounts.permissions import IsRole


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour consulter les notifications personnelles."""

    permission_classes = [IsAuthenticated]
    serializer_class = None  # À définir avec serializers.py
    filterset_fields = ['lu', 'type']
    ordering_fields = ['-date_envoi']

    def get_queryset(self):
        """Retourne uniquement les notifications de l'utilisateur connecté."""
        return Notification.objects.filter(destinataire=self.request.user)

    @action(detail=False, methods=['post'])
    def marquer_comme_lue(self, request):
        """Marque une notification comme lue."""
        notification_id = request.data.get('id')
        try:
            notification = Notification.objects.get(
                id=notification_id,
                destinataire=request.user
            )
            notification.marquer_comme_lue()
            return Response({'status': 'notification marquée comme lue'})
        except Notification.DoesNotExist:
            return Response(
                {'error': 'Notification non trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['post'])
    def marquer_toutes_comme_lues(self, request):
        """Marque toutes les notifications comme lues."""
        notifications = Notification.objects.filter(
            destinataire=request.user,
            lu=False
        )
        from django.utils import timezone
        count = notifications.update(
            lu=True,
            date_lecture=timezone.now()
        )
        return Response({
            'status': f'{count} notifications marquées comme lues'
        })

    @action(detail=False, methods=['get'])
    def non_lues(self, request):
        """Retourne le nombre de notifications non lues."""
        count = Notification.objects.filter(
            destinataire=request.user,
            lu=False
        ).count()
        return Response({'non_lues': count})


class MessageContactViewSet(viewsets.ModelViewSet):
    """ViewSet pour les messages internes entre utilisateurs."""

    permission_classes = [IsAuthenticated]
    serializer_class = None  # À définir avec serializers.py
    filterset_fields = ['lu', 'expediteur']
    ordering_fields = ['-date_envoi']

    def get_queryset(self):
        """Retourne les messages reçus et envoyés."""
        return MessageContact.objects.filter(
            Q(destinataire=self.request.user) |
            Q(expediteur=self.request.user)
        )

    def perform_create(self, serializer):
        """L'expéditeur est automatiquement l'utilisateur connecté."""
        serializer.save(expediteur=self.request.user)
