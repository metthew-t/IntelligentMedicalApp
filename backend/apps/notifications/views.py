"""
Notification views and API endpoints.
"""
import uuid
from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter

from apps.core.permissions import IsStaffUser
from .models import (
    NotificationTemplate,
    Notification,
    Message,
    NotificationPreference,
    NotificationLog
)
from .serializers import (
    NotificationTemplateSerializer,
    NotificationSerializer,
    NotificationCreateSerializer,
    MessageSerializer,
    MessageCreateSerializer,
    NotificationPreferenceSerializer,
    NotificationLogSerializer
)
from .services import NotificationService


class NotificationTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notification templates.
    Staff only.
    """
    queryset = NotificationTemplate.objects.filter(is_active=True)
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated, IsStaffUser]
    
    @extend_schema(
        summary="Test template rendering",
        description="Render template with sample context"
    )
    @action(detail=True, methods=['post'])
    def test_render(self, request, pk=None):
        """Test template rendering with context."""
        template = self.get_object()
        context = request.data.get('context', {})
        
        subject, body_text, body_html = template.render(context)
        
        return Response({
            'subject': subject,
            'body_text': body_text,
            'body_html': body_html,
        })


class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notifications.
    """
    queryset = Notification.objects.select_related('recipient', 'template')
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter notifications by current user."""
        user = self.request.user
        
        # Staff can see all, others see only their own
        if user.is_staff:
            return self.queryset
        
        return self.queryset.filter(recipient=user)
    
    def get_serializer_class(self):
        """Use different serializer for create action."""
        if self.action == 'create':
            return NotificationCreateSerializer
        return NotificationSerializer
    
    def create(self, request, *args, **kwargs):
        """Create and send notification."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get recipient
        from apps.accounts.models import User
        try:
            recipient = User.objects.get(id=serializer.validated_data['recipient_id'])
        except User.DoesNotExist:
            return Response(
                {'error': 'Recipient not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create notification
        notification = NotificationService.create_notification(
            recipient=recipient,
            channel=serializer.validated_data['channel'],
            message=serializer.validated_data.get('message', ''),
            subject=serializer.validated_data.get('subject', ''),
            priority=serializer.validated_data.get('priority', 'normal'),
            category=serializer.validated_data.get('category', 'appointment'),
            template_code=serializer.validated_data.get('template_code'),
            template_context=serializer.validated_data.get('template_context'),
            scheduled_at=serializer.validated_data.get('scheduled_at'),
            entity_type=serializer.validated_data.get('entity_type', ''),
            entity_id=serializer.validated_data.get('entity_id'),
            action_url=serializer.validated_data.get('action_url', ''),
            send_immediately=serializer.validated_data.get('send_immediately', True)
        )
        
        if notification:
            response_serializer = NotificationSerializer(notification)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(
                {'error': 'Notification blocked by user preferences or failed to create'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @extend_schema(
        summary="Get unread notifications",
        description="Get all unread notifications for current user"
    )
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread notifications."""
        notifications = self.get_queryset().filter(
            read_at__isnull=True,
            channel='in_app'
        ).order_by('-created_at')
        
        serializer = self.get_serializer(notifications, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Mark notification as read",
        description="Mark a specific notification as read"
    )
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark notification as read."""
        notification = self.get_object()
        notification.mark_as_read()
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Mark all as read",
        description="Mark all unread notifications as read for current user"
    )
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read."""
        updated = self.get_queryset().filter(
            read_at__isnull=True
        ).update(read_at=timezone.now())
        
        return Response({'marked_read': updated})
    
    @extend_schema(
        summary="Get notification statistics",
        description="Get counts by status, channel, category"
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get notification statistics."""
        from django.db.models import Count
        
        qs = self.get_queryset()
        
        stats = {
            'total': qs.count(),
            'unread': qs.filter(read_at__isnull=True, channel='in_app').count(),
            'by_status': dict(qs.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_channel': dict(qs.values('channel').annotate(count=Count('id')).values_list('channel', 'count')),
            'by_category': dict(qs.values('category').annotate(count=Count('id')).values_list('category', 'count')),
        }
        
        return Response(stats)


class MessageViewSet(viewsets.ModelViewSet):
    """
    ViewSet for secure patient-provider messaging.
    """
    queryset = Message.objects.select_related('sender', 'recipient', 'facility')
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter messages for current user."""
        user = self.request.user
        
        return self.queryset.filter(
            Q(sender=user) | Q(recipient=user)
        ).exclude(
            Q(sender=user, archived_by_sender=True) |
            Q(recipient=user, archived_by_recipient=True)
        )
    
    def get_serializer_class(self):
        """Use different serializer for create."""
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer
    
    def create(self, request, *args, **kwargs):
        """Create new message."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get recipient
        from apps.accounts.models import User
        try:
            recipient = User.objects.get(id=serializer.validated_data['recipient_id'])
        except User.DoesNotExist:
            return Response(
                {'error': 'Recipient not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get facility (user's first facility)
        facilities = request.user.get_facilities()
        if not facilities:
            return Response(
                {'error': 'User has no facility assigned'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Determine thread_id
        parent_message_id = serializer.validated_data.get('parent_message_id')
        if parent_message_id:
            try:
                parent_message = Message.objects.get(id=parent_message_id)
                thread_id = parent_message.thread_id
            except Message.DoesNotExist:
                return Response(
                    {'error': 'Parent message not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            thread_id = uuid.uuid4()
            parent_message = None
        
        # Create message
        message = Message.objects.create(
            sender=request.user,
            recipient=recipient,
            thread_id=thread_id,
            parent_message=parent_message,
            subject=serializer.validated_data['subject'],
            body=serializer.validated_data['body'],
            priority=serializer.validated_data.get('priority', 'normal'),
            category=serializer.validated_data.get('category', 'general'),
            entity_type=serializer.validated_data.get('entity_type', ''),
            entity_id=serializer.validated_data.get('entity_id'),
            facility=facilities[0]
        )
        
        # Send notification to recipient
        NotificationService.create_notification(
            recipient=recipient,
            channel='in_app',
            message=f"New message from {request.user.get_full_name()}: {serializer.validated_data['subject']}",
            subject="New Message",
            priority=serializer.validated_data.get('priority', 'normal'),
            category='administrative',
            entity_type='message',
            entity_id=message.id,
            action_url=f'/messages/{message.id}/',
            send_immediately=True
        )
        
        response_serializer = MessageSerializer(message)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @extend_schema(
        summary="Get inbox messages",
        description="Get received messages (not archived)"
    )
    @action(detail=False, methods=['get'])
    def inbox(self, request):
        """Get inbox messages."""
        messages = self.get_queryset().filter(
            recipient=request.user,
            archived_by_recipient=False
        ).order_by('-created_at')
        
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Get sent messages",
        description="Get sent messages (not archived)"
    )
    @action(detail=False, methods=['get'])
    def sent(self, request):
        """Get sent messages."""
        messages = self.get_queryset().filter(
            sender=request.user,
            archived_by_sender=False
        ).order_by('-created_at')
        
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Get unread messages",
        description="Get unread received messages"
    )
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread messages."""
        messages = self.get_queryset().filter(
            recipient=request.user,
            read_at__isnull=True
        ).order_by('-created_at')
        
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Get message thread",
        description="Get all messages in a thread"
    )
    @action(detail=True, methods=['get'])
    def thread(self, request, pk=None):
        """Get message thread."""
        message = self.get_object()
        thread_messages = message.get_thread_messages()
        
        serializer = self.get_serializer(thread_messages, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Mark message as read",
        description="Mark a message as read"
    )
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark message as read."""
        message = self.get_object()
        
        if message.recipient == request.user:
            message.mark_as_read()
        
        serializer = self.get_serializer(message)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Archive message",
        description="Archive a message"
    )
    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        """Archive message."""
        message = self.get_object()
        
        if message.sender == request.user:
            message.archived_by_sender = True
            message.save(update_fields=['archived_by_sender'])
        elif message.recipient == request.user:
            message.archived_by_recipient = True
            message.save(update_fields=['archived_by_recipient'])
        
        return Response({'status': 'archived'})


class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing notification preferences.
    """
    queryset = NotificationPreference.objects.all()
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter to current user's preferences."""
        return self.queryset.filter(user=self.request.user)
    
    @extend_schema(
        summary="Get my preferences",
        description="Get current user's notification preferences"
    )
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user's preferences."""
        prefs, created = NotificationPreference.objects.get_or_create(
            user=request.user
        )
        
        serializer = self.get_serializer(prefs)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Update my preferences",
        description="Update current user's notification preferences"
    )
    @action(detail=False, methods=['put', 'patch'])
    def update_me(self, request):
        """Update current user's preferences."""
        prefs, created = NotificationPreference.objects.get_or_create(
            user=request.user
        )
        
        serializer = self.get_serializer(
            prefs,
            data=request.data,
            partial=request.method == 'PATCH'
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data)
