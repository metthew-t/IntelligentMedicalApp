"""
Notification admin configuration.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import (
    NotificationTemplate,
    Notification,
    Message,
    NotificationPreference,
    NotificationLog
)


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    """Admin for notification templates."""
    
    list_display = [
        'code', 'name', 'category_badge', 'priority_badge',
        'channels_display', 'is_active'
    ]
    list_filter = ['category', 'priority', 'is_active']
    search_fields = ['code', 'name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['id', 'code', 'name', 'description', 'category', 'priority', 'is_active']
        }),
        ('Content', {
            'fields': ['subject', 'body_text', 'body_html']
        }),
        ('Channels', {
            'fields': [
                'supports_sms', 'supports_email', 'supports_push',
                'supports_in_app', 'supports_whatsapp'
            ]
        }),
        ('Variables', {
            'fields': ['available_variables']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def category_badge(self, obj):
        """Display category as badge."""
        return format_html(
            '<span style="background: #007bff; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            obj.category.upper()
        )
    category_badge.short_description = 'Category'
    
    def priority_badge(self, obj):
        """Display priority as badge."""
        colors = {
            'low': '#6c757d',
            'normal': '#28a745',
            'high': '#ffc107',
            'urgent': '#dc3545',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px; font-weight: bold;">{}</span>',
            colors.get(obj.priority, '#999'),
            obj.priority.upper()
        )
    priority_badge.short_description = 'Priority'
    
    def channels_display(self, obj):
        """Display supported channels."""
        channels = []
        if obj.supports_sms:
            channels.append('SMS')
        if obj.supports_email:
            channels.append('Email')
        if obj.supports_push:
            channels.append('Push')
        if obj.supports_in_app:
            channels.append('In-App')
        if obj.supports_whatsapp:
            channels.append('WhatsApp')
        
        return ', '.join(channels) or 'None'
    channels_display.short_description = 'Channels'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin for notifications."""
    
    list_display = [
        'id', 'recipient_link', 'channel_badge', 'status_badge',
        'priority_badge', 'category', 'scheduled_at', 'sent_at'
    ]
    list_filter = ['channel', 'status', 'priority', 'category', 'is_active']
    search_fields = ['recipient__email', 'subject', 'message', 'recipient_address']
    readonly_fields = [
        'id', 'sent_at', 'delivered_at', 'read_at', 'clicked_at',
        'provider_message_id', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'scheduled_at'
    
    fieldsets = [
        ('Recipient', {
            'fields': ['recipient', 'recipient_address']
        }),
        ('Content', {
            'fields': ['template', 'channel', 'subject', 'message', 'message_html']
        }),
        ('Classification', {
            'fields': ['priority', 'category', 'is_active']
        }),
        ('Status', {
            'fields': [
                'status', 'scheduled_at', 'sent_at', 'delivered_at',
                'read_at', 'clicked_at', 'action_taken'
            ]
        }),
        ('Delivery', {
            'fields': [
                'provider', 'provider_message_id', 'error_message',
                'retry_count', 'max_retries'
            ]
        }),
        ('Related Entity', {
            'fields': ['entity_type', 'entity_id', 'action_url']
        }),
        ('Metadata', {
            'fields': ['metadata']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def recipient_link(self, obj):
        """Display recipient as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.recipient.id,
            obj.recipient.get_full_name()
        )
    recipient_link.short_description = 'Recipient'
    
    def channel_badge(self, obj):
        """Display channel as badge."""
        colors = {
            'sms': '#17a2b8',
            'email': '#6610f2',
            'push': '#fd7e14',
            'in_app': '#20c997',
            'whatsapp': '#25d366',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.channel, '#999'),
            obj.channel.upper()
        )
    channel_badge.short_description = 'Channel'
    
    def status_badge(self, obj):
        """Display status as badge."""
        colors = {
            'pending': '#6c757d',
            'queued': '#17a2b8',
            'sending': '#ffc107',
            'sent': '#28a745',
            'delivered': '#28a745',
            'failed': '#dc3545',
            'cancelled': '#6c757d',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px; font-weight: bold;">{}</span>',
            colors.get(obj.status, '#999'),
            obj.status.upper()
        )
    status_badge.short_description = 'Status'
    
    def priority_badge(self, obj):
        """Display priority as badge."""
        colors = {
            'low': '#6c757d',
            'normal': '#28a745',
            'high': '#ffc107',
            'urgent': '#dc3545',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.priority, '#999'),
            obj.priority.upper()
        )
    priority_badge.short_description = 'Priority'
    
    actions = ['resend_notifications', 'cancel_notifications']
    
    def resend_notifications(self, request, queryset):
        """Bulk action to resend notifications."""
        from .services import NotificationService
        
        sent_count = 0
        for notification in queryset:
            if NotificationService.send_notification(notification):
                sent_count += 1
        
        self.message_user(request, f'{sent_count} notifications resent.')
    resend_notifications.short_description = 'Resend selected notifications'
    
    def cancel_notifications(self, request, queryset):
        """Bulk action to cancel notifications."""
        updated = queryset.update(status='cancelled', is_active=False)
        self.message_user(request, f'{updated} notifications cancelled.')
    cancel_notifications.short_description = 'Cancel selected notifications'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Admin for messages."""
    
    list_display = [
        'id', 'sender_link', 'recipient_link', 'subject',
        'priority_badge', 'read_badge', 'created_at'
    ]
    list_filter = ['priority', 'category', 'facility']
    search_fields = ['sender__email', 'recipient__email', 'subject', 'body']
    readonly_fields = ['id', 'thread_id', 'read_at', 'replied_at', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = [
        ('Participants', {
            'fields': ['sender', 'recipient', 'facility']
        }),
        ('Thread', {
            'fields': ['thread_id', 'parent_message']
        }),
        ('Content', {
            'fields': ['subject', 'body', 'priority', 'category']
        }),
        ('Status', {
            'fields': [
                'read_at', 'replied_at', 'archived_by_sender',
                'archived_by_recipient'
            ]
        }),
        ('Related Entity', {
            'fields': ['entity_type', 'entity_id']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def sender_link(self, obj):
        """Display sender as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.sender.id,
            obj.sender.get_full_name()
        )
    sender_link.short_description = 'Sender'
    
    def recipient_link(self, obj):
        """Display recipient as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.recipient.id,
            obj.recipient.get_full_name()
        )
    recipient_link.short_description = 'Recipient'
    
    def priority_badge(self, obj):
        """Display priority as badge."""
        colors = {
            'low': '#6c757d',
            'normal': '#28a745',
            'high': '#ffc107',
            'urgent': '#dc3545',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.priority, '#999'),
            obj.priority.upper()
        )
    priority_badge.short_description = 'Priority'
    
    def read_badge(self, obj):
        """Display read status."""
        if obj.read_at:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 8px; '
                'border-radius: 3px; font-size: 11px;">✓ Read</span>'
            )
        return format_html(
            '<span style="background: #ffc107; color: black; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">● Unread</span>'
        )
    read_badge.short_description = 'Status'


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """Admin for notification preferences."""
    
    list_display = [
        'user_link', 'channels_display', 'categories_display',
        'quiet_hours_display'
    ]
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = [
        ('User', {
            'fields': ['user']
        }),
        ('Channels', {
            'fields': [
                'sms_enabled', 'email_enabled', 'push_enabled',
                'in_app_enabled', 'whatsapp_enabled'
            ]
        }),
        ('Categories', {
            'fields': [
                'appointment_reminders', 'clinical_updates',
                'administrative_notices', 'billing_notifications',
                'emergency_alerts', 'marketing_messages'
            ]
        }),
        ('Timing', {
            'fields': [
                'quiet_hours_start', 'quiet_hours_end',
                'reminder_24h_before', 'reminder_2h_before',
                'reminder_30min_before'
            ]
        }),
        ('Contact', {
            'fields': ['preferred_phone', 'preferred_email']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def user_link(self, obj):
        """Display user as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.user.id,
            obj.user.get_full_name()
        )
    user_link.short_description = 'User'
    
    def channels_display(self, obj):
        """Display enabled channels."""
        channels = []
        if obj.sms_enabled:
            channels.append('SMS')
        if obj.email_enabled:
            channels.append('Email')
        if obj.push_enabled:
            channels.append('Push')
        if obj.in_app_enabled:
            channels.append('In-App')
        if obj.whatsapp_enabled:
            channels.append('WhatsApp')
        
        return ', '.join(channels) or 'None'
    channels_display.short_description = 'Enabled Channels'
    
    def categories_display(self, obj):
        """Display enabled categories."""
        categories = []
        if obj.appointment_reminders:
            categories.append('Appointments')
        if obj.clinical_updates:
            categories.append('Clinical')
        if obj.administrative_notices:
            categories.append('Admin')
        if obj.billing_notifications:
            categories.append('Billing')
        if obj.emergency_alerts:
            categories.append('Emergency')
        if obj.marketing_messages:
            categories.append('Marketing')
        
        return ', '.join(categories) or 'None'
    categories_display.short_description = 'Enabled Categories'
    
    def quiet_hours_display(self, obj):
        """Display quiet hours."""
        if obj.quiet_hours_start and obj.quiet_hours_end:
            return f"{obj.quiet_hours_start.strftime('%H:%M')} - {obj.quiet_hours_end.strftime('%H:%M')}"
        return 'Not set'
    quiet_hours_display.short_description = 'Quiet Hours'


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    """Admin for notification logs."""
    
    list_display = ['timestamp', 'notification_link', 'event_badge', 'details_preview']
    list_filter = ['event_type', 'timestamp']
    readonly_fields = ['id', 'timestamp', 'notification', 'event_type', 'details', 'metadata']
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        """Disable adding logs manually."""
        return False
    
    def notification_link(self, obj):
        """Display notification as link."""
        return format_html(
            '<a href="/admin/notifications/notification/{}/change/">Notification {}</a>',
            obj.notification.id,
            str(obj.notification.id)[:8]
        )
    notification_link.short_description = 'Notification'
    
    def event_badge(self, obj):
        """Display event type as badge."""
        colors = {
            'created': '#6c757d',
            'queued': '#17a2b8',
            'sent': '#28a745',
            'delivered': '#28a745',
            'failed': '#dc3545',
            'read': '#007bff',
            'clicked': '#6610f2',
            'retried': '#ffc107',
            'cancelled': '#6c757d',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.event_type, '#999'),
            obj.event_type.upper()
        )
    event_badge.short_description = 'Event'
    
    def details_preview(self, obj):
        """Preview of details."""
        return obj.details[:50] + '...' if len(obj.details) > 50 else obj.details
    details_preview.short_description = 'Details'
