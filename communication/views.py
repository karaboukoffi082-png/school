"""Views for the communication app."""

import django_filters
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q

from .models import TypeNotification, Notification, MessageContact
from .serializers import (
    TypeNotificationSerializer,
    NotificationSerializer,
    NotificationCreateSerializer,
    MessageContactSerializer,
    MessageContactCreateSerializer,
)
from accounts.permissions import IsRole


class TypeNotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing notification types."""

    queryset = TypeNotification.objects.all()
    serializer_class = TypeNotificationSerializer
    search_fields = ['nom']
    ordering_fields = ['nom']


class NotificationFilter(django_filters.FilterSet):
    """Filter for NotificationViewSet."""

    date_after = django_filters.DateTimeFilter(field_name='date_envoi', lookup_expr='gte')
    date_before = django_filters.DateTimeFilter(field_name='date_envoi', lookup_expr='lte')

    class Meta:
        model = Notification
        fields = {
            'destinataire': ['exact'],
            'type': ['exact'],
            'canal': ['exact'],
            'lu': ['exact'],
        }


class NotificationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing notifications."""

    queryset = Notification.objects.select_related('destinataire', 'type').all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return NotificationCreateSerializer
        return NotificationSerializer

    filterset_class = NotificationFilter
    search_fields = ['titre', 'message']
    ordering_fields = ['date_envoi', 'lu']

    def get_queryset(self):
        """Non-admin users can only see their own notifications."""
        queryset = super().get_queryset()
        user = self.request.user
        if user.role not in ['super_admin', 'directeur']:
            queryset = queryset.filter(destinataire=user)
        return queryset

    def get_permissions(self):
        if self.action in ['create', 'destroy']:
            return [
                IsAuthenticated(),
                IsRole(allowed_roles=['super_admin', 'directeur']),
            ]
        if self.action in ['update', 'partial_update']:
            # Users can mark their own notifications as read
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='unread-count')
    def unread_count(self, request):
        """Get the number of unread notifications for the current user."""
        count = request.user.notifications.filter(lu=False).count()
        return Response({'unread_count': count})

    @action(detail=False, methods=['post'], url_path='mark-all-read')
    def mark_all_read(self, request):
        """Mark all notifications as read for the current user."""
        updated = request.user.notifications.filter(lu=False).update(lu=True)
        return Response({
            'message': f'{updated} notification(s) marquée(s) comme lue(s).',
        })


class MessageContactFilter(django_filters.FilterSet):
    """Filter for MessageContactViewSet."""

    date_after = django_filters.DateTimeFilter(field_name='date_envoi', lookup_expr='gte')
    date_before = django_filters.DateTimeFilter(field_name='date_envoi', lookup_expr='lte')

    class Meta:
        model = MessageContact
        fields = {
            'expediteur': ['exact'],
            'destinataire': ['exact'],
            'lu': ['exact'],
            'parent_reponse': ['exact', 'isnull'],
        }


class MessageContactViewSet(viewsets.ModelViewSet):
    """ViewSet for managing internal messages."""

    queryset = MessageContact.objects.select_related(
        'expediteur', 'destinataire', 'parent_reponse',
    ).all()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return MessageContactCreateSerializer
        return MessageContactSerializer

    filterset_class = MessageContactFilter
    search_fields = [
        'sujet', 'contenu',
        'expediteur__first_name', 'expediteur__last_name',
        'destinataire__first_name', 'destinataire__last_name',
    ]
    ordering_fields = ['date_envoi']

    def get_queryset(self):
        """Users can only see messages where they are sender or recipient."""
        queryset = super().get_queryset()
        user = self.request.user
        if user.role not in ['super_admin', 'directeur']:
            queryset = queryset.filter(
                Q(expediteur=user) | Q(destinataire=user),
            )
        return queryset

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='inbox')
    def inbox(self, request):
        """Get the current user's received messages."""
        messages = request.user.messages_recus.all()
        page = self.paginate_queryset(messages)
        if page is not None:
            serializer = MessageContactSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = MessageContactSerializer(messages, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='sent')
    def sent(self, request):
        """Get the current user's sent messages."""
        messages = request.user.messages_envoyes.all()
        page = self.paginate_queryset(messages)
        if page is not None:
            serializer = MessageContactSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = MessageContactSerializer(messages, many=True)
        return Response(serializer.data)
