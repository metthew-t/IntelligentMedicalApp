"""
Notification serializers.
"""
from rest_framework import serializers
from .models import (
    NotificationTemplate,
    Notification,
    Message,
    NotificationPreference,
    NotificationLog
)


class NotificationTemplateSerializer(serializers.ModelSerializer):
    """Serializer for notification templates."""
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'code', 'name', 'description', 'subject', 'body_text',
            'body_html', 'supports_sms', 'supports_email', 'supports_push',
            'supports_in_app', 'supports_whatsapp', 'category', 'priority',
            'available_variables', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for notifications."""
    
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True, allow_null=True)
    is_read = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'recipient_name', 'template', 'template_name',
            'channel', 'subject', 'message', 'message_html', 'priority',
            'category', 'status', 'scheduled_at', 'sent_at', 'delivered_at',
            'read_at', 'is_read', 'clicked_at', 'action_taken',
            'recipient_address', 'provider', 'provider_message_id',
            'error_message', 'retry_count', 'entity_type', 'entity_id',
            'action_url', 'metadata', 'created_at'
        ]
        read_only_fields = [
            'id', 'recipient', 'sent_at', 'delivered_at', 'read_at',
            'clicked_at', 'provider', 'provider_message_id', 'created_at'
        ]
    
    def get_is_read(self, obj):
        """Check if notification has been read."""
        return obj.read_at is not None


class NotificationCreateSerializer(serializers.Serializer):
    """Serializer for creating notifications."""
    
    recipient_id = serializers.UUIDField()
    channel = serializers.ChoiceField(choices=['sms', 'email', 'push', 'in_app', 'whatsapp'])
    message = serializers.CharField()
    subject = serializers.CharField(required=False, allow_blank=True)
    priority = serializers.ChoiceField(
        choices=['low', 'normal', 'high', 'urgent'],
        default='normal'
    )
    category = serializers.ChoiceField(
        choices=['appointment', 'clinical', 'administrative', 'billing', 'emergency', 'marketing'],
        default='appointment'
    )
    template_code = serializers.CharField(required=False, allow_blank=True)
    template_context = serializers.JSONField(required=False)
    scheduled_at = serializers.DateTimeField(required=False)
    entity_type = serializers.CharField(required=False, allow_blank=True)
    entity_id = serializers.UUIDField(required=False, allow_null=True)
    action_url = serializers.CharField(required=False, allow_blank=True)
    send_immediately = serializers.BooleanField(default=True)


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for secure messages."""
    
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)
    is_read = serializers.SerializerMethodField()
    reply_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'sender_name', 'recipient', 'recipient_name',
            'thread_id', 'parent_message', 'subject', 'body', 'priority',
            'category', 'read_at', 'is_read', 'replied_at', 'reply_count',
            'archived_by_sender', 'archived_by_recipient', 'entity_type',
            'entity_id', 'facility', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'sender', 'thread_id', 'read_at', 'replied_at', 'created_at', 'updated_at'
        ]
    
    def get_is_read(self, obj):
        """Check if message has been read."""
        return obj.read_at is not None
    
    def get_reply_count(self, obj):
        """Get count of replies."""
        return obj.replies.count()


class MessageCreateSerializer(serializers.Serializer):
    """Serializer for creating messages."""
    
    recipient_id = serializers.UUIDField()
    subject = serializers.CharField(max_length=255)
    body = serializers.CharField()
    priority = serializers.ChoiceField(
        choices=['low', 'normal', 'high', 'urgent'],
        default='normal'
    )
    category = serializers.ChoiceField(
        choices=['general', 'appointment', 'prescription', 'test_results', 'billing', 'referral', 'other'],
        default='general'
    )
    parent_message_id = serializers.UUIDField(required=False, allow_null=True)
    entity_type = serializers.CharField(required=False, allow_blank=True)
    entity_id = serializers.UUIDField(required=False, allow_null=True)


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for notification preferences."""
    
    class Meta:
        model = NotificationPreference
        fields = [
            'id', 'user', 'sms_enabled', 'email_enabled', 'push_enabled',
            'in_app_enabled', 'whatsapp_enabled', 'appointment_reminders',
            'clinical_updates', 'administrative_notices', 'billing_notifications',
            'emergency_alerts', 'marketing_messages', 'quiet_hours_start',
            'quiet_hours_end', 'reminder_24h_before', 'reminder_2h_before',
            'reminder_30min_before', 'preferred_phone', 'preferred_email',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class NotificationLogSerializer(serializers.ModelSerializer):
    """Serializer for notification logs."""
    
    class Meta:
        model = NotificationLog
        fields = ['id', 'notification', 'timestamp', 'event_type', 'details', 'metadata']
        read_only_fields = ['id', 'timestamp']
