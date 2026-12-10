"""
Notification and messaging models.

Supports multiple channels: SMS, Email, Push, In-App, WhatsApp
"""
import uuid
from django.db import models
from django.utils import timezone
from apps.core.models import BaseModel


class NotificationTemplate(BaseModel):
    """
    Reusable notification templates with variable substitution.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Template identification
    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique template code (e.g., 'appointment_reminder_24h')"
    )
    name = models.CharField(
        max_length=255,
        help_text="Human-readable template name"
    )
    description = models.TextField(blank=True)
    
    # Template content
    subject = models.CharField(
        max_length=255,
        blank=True,
        help_text="Subject line for email/push notifications"
    )
    body_text = models.TextField(
        help_text="Plain text body with {{variable}} placeholders"
    )
    body_html = models.TextField(
        blank=True,
        help_text="HTML body for email (optional)"
    )
    
    # Channel support
    supports_sms = models.BooleanField(default=True)
    supports_email = models.BooleanField(default=True)
    supports_push = models.BooleanField(default=True)
    supports_in_app = models.BooleanField(default=True)
    supports_whatsapp = models.BooleanField(default=False)
    
    # Category
    category = models.CharField(
        max_length=50,
        choices=[
            ('appointment', 'Appointment'),
            ('clinical', 'Clinical'),
            ('administrative', 'Administrative'),
            ('billing', 'Billing'),
            ('emergency', 'Emergency'),
            ('marketing', 'Marketing'),
        ],
        default='appointment'
    )
    
    # Priority
    priority = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('normal', 'Normal'),
            ('high', 'High'),
            ('urgent', 'Urgent'),
        ],
        default='normal'
    )
    
    # Variables documentation
    available_variables = models.JSONField(
        default=dict,
        help_text="Dictionary of available variables and their descriptions"
    )
    
    class Meta:
        db_table = 'notifications_template'
        verbose_name = 'Notification Template'
        verbose_name_plural = 'Notification Templates'
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    def render(self, context):
        """
        Render template with context variables.
        
        Args:
            context: Dictionary of variables to substitute
        
        Returns:
            tuple: (subject, body_text, body_html)
        """
        import re
        
        def replace_vars(text, ctx):
            """Replace {{variable}} with values from context."""
            if not text:
                return text
            
            def replacer(match):
                var_name = match.group(1)
                return str(ctx.get(var_name, f'{{{{ {var_name} }}}}'))
            
            return re.sub(r'\{\{(\w+)\}\}', replacer, text)
        
        subject = replace_vars(self.subject, context)
        body_text = replace_vars(self.body_text, context)
        body_html = replace_vars(self.body_html, context) if self.body_html else None
        
        return subject, body_text, body_html


class Notification(BaseModel):
    """
    Individual notification sent to a user.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Recipient
    recipient = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text="User receiving the notification"
    )
    
    # Template (optional - can send without template)
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )
    
    # Channel
    channel = models.CharField(
        max_length=20,
        choices=[
            ('sms', 'SMS'),
            ('email', 'Email'),
            ('push', 'Push Notification'),
            ('in_app', 'In-App'),
            ('whatsapp', 'WhatsApp'),
        ],
        help_text="Delivery channel"
    )
    
    # Content (rendered from template or custom)
    subject = models.CharField(max_length=255, blank=True)
    message = models.TextField(help_text="Notification message")
    message_html = models.TextField(blank=True, help_text="HTML version for email")
    
    # Priority
    priority = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('normal', 'Normal'),
            ('high', 'High'),
            ('urgent', 'Urgent'),
        ],
        default='normal'
    )
    
    # Category
    category = models.CharField(
        max_length=50,
        choices=[
            ('appointment', 'Appointment'),
            ('clinical', 'Clinical'),
            ('administrative', 'Administrative'),
            ('billing', 'Billing'),
            ('emergency', 'Emergency'),
            ('marketing', 'Marketing'),
        ],
        default='appointment'
    )
    
    # Delivery status
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('queued', 'Queued'),
            ('sending', 'Sending'),
            ('sent', 'Sent'),
            ('delivered', 'Delivered'),
            ('failed', 'Failed'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    
    # Timestamps
    scheduled_at = models.DateTimeField(
        help_text="When to send (null = send immediately)"
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    # Read status (for in-app notifications)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Interaction tracking
    clicked_at = models.DateTimeField(null=True, blank=True)
    action_taken = models.BooleanField(default=False)
    
    # Delivery details
    recipient_address = models.CharField(
        max_length=255,
        help_text="Phone number, email address, device token, etc."
    )
    provider = models.CharField(
        max_length=50,
        blank=True,
        help_text="Provider used (Twilio, AWS SES, Firebase, etc.)"
    )
    provider_message_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="External provider's message ID"
    )
    
    # Error handling
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    
    # Related entity (generic foreign key)
    entity_type = models.CharField(
        max_length=50,
        blank=True,
        help_text="Type of related entity (appointment, prescription, etc.)"
    )
    entity_id = models.UUIDField(
        null=True,
        blank=True,
        help_text="ID of related entity"
    )
    
    # Action URL (for clickable notifications)
    action_url = models.CharField(max_length=500, blank=True)
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional data (template context, etc.)"
    )
    
    class Meta:
        db_table = 'notifications_notification'
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-scheduled_at']
        indexes = [
            models.Index(fields=['recipient', 'read_at']),
            models.Index(fields=['status', 'scheduled_at']),
            models.Index(fields=['channel', 'status']),
            models.Index(fields=['entity_type', 'entity_id']),
        ]
    
    def __str__(self):
        return f"{self.channel.upper()} to {self.recipient.get_full_name()} - {self.subject or self.message[:50]}"
    
    def mark_as_read(self):
        """Mark in-app notification as read."""
        if not self.read_at:
            self.read_at = timezone.now()
            self.save(update_fields=['read_at'])
    
    def mark_as_sent(self, provider_message_id=None):
        """Mark notification as sent."""
        self.status = 'sent'
        self.sent_at = timezone.now()
        if provider_message_id:
            self.provider_message_id = provider_message_id
        self.save(update_fields=['status', 'sent_at', 'provider_message_id'])
    
    def mark_as_delivered(self):
        """Mark notification as delivered."""
        self.status = 'delivered'
        self.delivered_at = timezone.now()
        self.save(update_fields=['status', 'delivered_at'])
    
    def mark_as_failed(self, error_message):
        """Mark notification as failed."""
        self.status = 'failed'
        self.error_message = error_message
        self.retry_count += 1
        self.save(update_fields=['status', 'error_message', 'retry_count'])
    
    def should_retry(self):
        """Check if notification should be retried."""
        return self.status == 'failed' and self.retry_count < self.max_retries


class Message(BaseModel):
    """
    Secure messaging between patients and providers.
    Similar to patient portal messaging.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Participants
    sender = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    recipient = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='received_messages'
    )
    
    # Thread management
    thread_id = models.UUIDField(
        help_text="Groups related messages together"
    )
    parent_message = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies'
    )
    
    # Content
    subject = models.CharField(
        max_length=255,
        help_text="Message subject"
    )
    body = models.TextField(help_text="Message body")
    
    # Priority
    priority = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('normal', 'Normal'),
            ('high', 'High'),
            ('urgent', 'Urgent'),
        ],
        default='normal'
    )
    
    # Category
    category = models.CharField(
        max_length=50,
        choices=[
            ('general', 'General Question'),
            ('appointment', 'Appointment Related'),
            ('prescription', 'Prescription Request'),
            ('test_results', 'Test Results Question'),
            ('billing', 'Billing Question'),
            ('referral', 'Referral'),
            ('other', 'Other'),
        ],
        default='general'
    )
    
    # Status
    read_at = models.DateTimeField(null=True, blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    archived_by_sender = models.BooleanField(default=False)
    archived_by_recipient = models.BooleanField(default=False)
    
    # Related entity
    entity_type = models.CharField(max_length=50, blank=True)
    entity_id = models.UUIDField(null=True, blank=True)
    
    # Facility context
    facility = models.ForeignKey(
        'organizations.Facility',
        on_delete=models.CASCADE,
        related_name='messages',
        help_text="Facility this message belongs to"
    )
    
    class Meta:
        db_table = 'notifications_message'
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['thread_id', 'created_at']),
            models.Index(fields=['sender', 'read_at']),
            models.Index(fields=['recipient', 'read_at']),
            models.Index(fields=['facility', 'created_at']),
        ]
    
    def __str__(self):
        return f"From {self.sender.get_full_name()} to {self.recipient.get_full_name()}: {self.subject}"
    
    def mark_as_read(self):
        """Mark message as read."""
        if not self.read_at:
            self.read_at = timezone.now()
            self.save(update_fields=['read_at'])
    
    def get_thread_messages(self):
        """Get all messages in this thread."""
        return Message.objects.filter(
            thread_id=self.thread_id
        ).order_by('created_at')


class NotificationPreference(BaseModel):
    """
    User preferences for notifications.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    
    # Channel preferences
    sms_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    push_enabled = models.BooleanField(default=True)
    in_app_enabled = models.BooleanField(default=True)
    whatsapp_enabled = models.BooleanField(default=False)
    
    # Category preferences
    appointment_reminders = models.BooleanField(default=True)
    clinical_updates = models.BooleanField(default=True)
    administrative_notices = models.BooleanField(default=True)
    billing_notifications = models.BooleanField(default=True)
    emergency_alerts = models.BooleanField(default=True)
    marketing_messages = models.BooleanField(default=False)
    
    # Timing preferences
    quiet_hours_start = models.TimeField(
        null=True,
        blank=True,
        help_text="Start of quiet hours (no non-urgent notifications)"
    )
    quiet_hours_end = models.TimeField(
        null=True,
        blank=True,
        help_text="End of quiet hours"
    )
    
    # Appointment reminder timing
    reminder_24h_before = models.BooleanField(default=True)
    reminder_2h_before = models.BooleanField(default=True)
    reminder_30min_before = models.BooleanField(default=False)
    
    # Preferred contact info
    preferred_phone = models.CharField(max_length=20, blank=True)
    preferred_email = models.EmailField(blank=True)
    
    class Meta:
        db_table = 'notifications_preference'
        verbose_name = 'Notification Preference'
        verbose_name_plural = 'Notification Preferences'
    
    def __str__(self):
        return f"Notification preferences for {self.user.get_full_name()}"
    
    def is_in_quiet_hours(self):
        """Check if current time is within quiet hours."""
        if not self.quiet_hours_start or not self.quiet_hours_end:
            return False
        
        now_time = timezone.localtime().time()
        
        if self.quiet_hours_start < self.quiet_hours_end:
            # Normal case: 22:00 - 08:00
            return self.quiet_hours_start <= now_time <= self.quiet_hours_end
        else:
            # Crosses midnight: 22:00 - 08:00 next day
            return now_time >= self.quiet_hours_start or now_time <= self.quiet_hours_end
    
    def should_send_notification(self, channel, category, priority):
        """
        Check if notification should be sent based on preferences.
        
        Args:
            channel: Notification channel
            category: Notification category
            priority: Notification priority
        
        Returns:
            bool: True if should send
        """
        # Always send urgent notifications
        if priority == 'urgent':
            return True
        
        # Check channel preference
        channel_enabled = {
            'sms': self.sms_enabled,
            'email': self.email_enabled,
            'push': self.push_enabled,
            'in_app': self.in_app_enabled,
            'whatsapp': self.whatsapp_enabled,
        }.get(channel, True)
        
        if not channel_enabled:
            return False
        
        # Check category preference
        category_enabled = {
            'appointment': self.appointment_reminders,
            'clinical': self.clinical_updates,
            'administrative': self.administrative_notices,
            'billing': self.billing_notifications,
            'emergency': self.emergency_alerts,
            'marketing': self.marketing_messages,
        }.get(category, True)
        
        if not category_enabled:
            return False
        
        # Check quiet hours (except for urgent)
        if priority != 'urgent' and self.is_in_quiet_hours():
            return False
        
        return True


class NotificationLog(models.Model):
    """
    Audit log for all notification activities.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name='logs'
    )
    
    timestamp = models.DateTimeField(auto_now_add=True)
    event_type = models.CharField(
        max_length=50,
        choices=[
            ('created', 'Created'),
            ('queued', 'Queued'),
            ('sent', 'Sent'),
            ('delivered', 'Delivered'),
            ('failed', 'Failed'),
            ('read', 'Read'),
            ('clicked', 'Clicked'),
            ('retried', 'Retried'),
            ('cancelled', 'Cancelled'),
        ]
    )
    details = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'notifications_log'
        verbose_name = 'Notification Log'
        verbose_name_plural = 'Notification Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['notification', 'timestamp']),
            models.Index(fields=['event_type', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.event_type} - {self.notification}"
