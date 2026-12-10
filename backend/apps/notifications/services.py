"""
Notification services for sending messages via various channels.

Supports: SMS (Twilio), Email (AWS SES/SMTP), Push (Firebase), WhatsApp
"""
import logging
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

from .models import Notification, NotificationTemplate, NotificationLog, NotificationPreference

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Main service for creating and sending notifications.
    """
    
    @staticmethod
    def create_notification(
        recipient,
        channel,
        message,
        subject='',
        priority='normal',
        category='appointment',
        template_code=None,
        template_context=None,
        scheduled_at=None,
        entity_type='',
        entity_id=None,
        action_url='',
        send_immediately=True
    ):
        """
        Create a notification (optionally send immediately).
        
        Args:
            recipient: User object
            channel: 'sms', 'email', 'push', 'in_app', 'whatsapp'
            message: Message text (or will be rendered from template)
            subject: Subject line (for email/push)
            priority: 'low', 'normal', 'high', 'urgent'
            category: Notification category
            template_code: Optional template code to use
            template_context: Context dict for template rendering
            scheduled_at: When to send (None = now)
            entity_type: Related entity type
            entity_id: Related entity ID
            action_url: URL for clickable notifications
            send_immediately: Whether to send right away
        
        Returns:
            Notification object
        """
        # Check user preferences
        try:
            prefs = recipient.notification_preferences
        except NotificationPreference.DoesNotExist:
            # Create default preferences
            prefs = NotificationPreference.objects.create(user=recipient)
        
        # Check if should send based on preferences
        if not prefs.should_send_notification(channel, category, priority):
            logger.info(
                f"Skipping notification to {recipient.email} - blocked by user preferences"
            )
            return None
        
        # Render from template if provided
        message_html = ''
        if template_code:
            try:
                template = NotificationTemplate.objects.get(
                    code=template_code,
                    is_active=True
                )
                subject, message, message_html = template.render(template_context or {})
                # Ensure message_html is not None
                message_html = message_html or ''
            except NotificationTemplate.DoesNotExist:
                logger.error(f"Template not found: {template_code}")
        
        # Ensure message_html is never None
        if not message_html:
            message_html = ''
        
        # Determine recipient address
        recipient_address = NotificationService._get_recipient_address(
            recipient, channel, prefs
        )
        
        if not recipient_address:
            logger.error(
                f"No {channel} address found for user {recipient.email}"
            )
            return None
        
        # Create notification
        notification = Notification.objects.create(
            recipient=recipient,
            template=NotificationTemplate.objects.filter(code=template_code).first() if template_code else None,
            channel=channel,
            subject=subject,
            message=message,
            message_html=message_html,
            priority=priority,
            category=category,
            scheduled_at=scheduled_at or timezone.now(),
            recipient_address=recipient_address,
            entity_type=entity_type,
            entity_id=entity_id,
            action_url=action_url,
            metadata=template_context or {},
        )
        
        # Log creation
        NotificationLog.objects.create(
            notification=notification,
            event_type='created',
            details=f"Notification created for {channel}"
        )
        
        # Send immediately if requested and scheduled for now
        if send_immediately and (not scheduled_at or scheduled_at <= timezone.now()):
            NotificationService.send_notification(notification)
        
        return notification
    
    @staticmethod
    def _get_recipient_address(user, channel, prefs):
        """Get recipient address for channel."""
        if channel == 'sms':
            return prefs.preferred_phone or user.phone
        elif channel == 'email':
            return prefs.preferred_email or user.email
        elif channel == 'push':
            # Would get device token from user profile/device table
            return 'device_token_placeholder'
        elif channel == 'in_app':
            return user.email  # In-app doesn't need external address
        elif channel == 'whatsapp':
            return prefs.preferred_phone or user.phone
        return None
    
    @staticmethod
    def send_notification(notification):
        """
        Send notification via appropriate channel.
        
        Args:
            notification: Notification object
        
        Returns:
            bool: Success status
        """
        try:
            notification.status = 'sending'
            notification.save(update_fields=['status'])
            
            # Route to appropriate sender
            if notification.channel == 'sms':
                success = SMSService.send(notification)
            elif notification.channel == 'email':
                success = EmailService.send(notification)
            elif notification.channel == 'push':
                success = PushService.send(notification)
            elif notification.channel == 'in_app':
                success = InAppService.send(notification)
            elif notification.channel == 'whatsapp':
                success = WhatsAppService.send(notification)
            else:
                logger.error(f"Unknown channel: {notification.channel}")
                success = False
            
            if success:
                notification.mark_as_sent()
                NotificationLog.objects.create(
                    notification=notification,
                    event_type='sent',
                    details=f"Successfully sent via {notification.channel}"
                )
            else:
                notification.mark_as_failed(f"Failed to send via {notification.channel}")
                NotificationLog.objects.create(
                    notification=notification,
                    event_type='failed',
                    details=f"Failed to send via {notification.channel}"
                )
            
            return success
            
        except Exception as e:
            logger.exception(f"Error sending notification {notification.id}: {str(e)}")
            notification.mark_as_failed(str(e))
            return False
    
    @staticmethod
    def send_pending_notifications():
        """
        Send all pending scheduled notifications.
        Called by scheduled task (Celery/cron).
        """
        now = timezone.now()
        
        pending = Notification.objects.filter(
            status='pending',
            scheduled_at__lte=now,
            is_active=True
        )
        
        sent_count = 0
        failed_count = 0
        
        for notification in pending:
            if NotificationService.send_notification(notification):
                sent_count += 1
            else:
                failed_count += 1
        
        logger.info(
            f"Batch send complete: {sent_count} sent, {failed_count} failed"
        )
        
        return sent_count, failed_count
    
    @staticmethod
    def retry_failed_notifications():
        """Retry failed notifications that haven't exceeded max retries."""
        failed = Notification.objects.filter(
            status='failed',
            is_active=True
        )
        
        retried_count = 0
        
        for notification in failed:
            if notification.should_retry():
                if NotificationService.send_notification(notification):
                    retried_count += 1
                    NotificationLog.objects.create(
                        notification=notification,
                        event_type='retried',
                        details=f"Retry attempt {notification.retry_count}"
                    )
        
        logger.info(f"Retry complete: {retried_count} notifications retried")
        return retried_count


class SMSService:
    """SMS sending service (Twilio or similar)."""
    
    @staticmethod
    def send(notification):
        """
        Send SMS notification.
        
        In production, integrate with Twilio, AWS SNS, or similar.
        For now, we'll simulate sending.
        """
        try:
            # Mock mode - would integrate with Twilio in production
            mock_mode = getattr(settings, 'SMS_MOCK_MODE', True)
            
            if mock_mode:
                logger.info(
                    f"[MOCK SMS] To: {notification.recipient_address}, "
                    f"Message: {notification.message[:50]}..."
                )
                notification.provider = 'Mock SMS'
                notification.provider_message_id = f"mock_sms_{notification.id}"
                return True
            
            # Real Twilio integration would go here:
            # from twilio.rest import Client
            # client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            # message = client.messages.create(
            #     body=notification.message,
            #     from_=settings.TWILIO_PHONE_NUMBER,
            #     to=notification.recipient_address
            # )
            # notification.provider = 'Twilio'
            # notification.provider_message_id = message.sid
            # return True
            
            return True
            
        except Exception as e:
            logger.exception(f"SMS send error: {str(e)}")
            return False


class EmailService:
    """Email sending service."""
    
    @staticmethod
    def send(notification):
        """Send email notification."""
        try:
            mock_mode = getattr(settings, 'EMAIL_MOCK_MODE', True)
            
            if mock_mode:
                logger.info(
                    f"[MOCK EMAIL] To: {notification.recipient_address}, "
                    f"Subject: {notification.subject}, "
                    f"Message: {notification.message[:50]}..."
                )
                notification.provider = 'Mock Email'
                notification.provider_message_id = f"mock_email_{notification.id}"
                return True
            
            # Real email sending
            from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@hospital.et')
            
            # Use HTML if available
            if notification.message_html:
                from django.core.mail import EmailMultiAlternatives
                email = EmailMultiAlternatives(
                    subject=notification.subject,
                    body=notification.message,
                    from_email=from_email,
                    to=[notification.recipient_address]
                )
                email.attach_alternative(notification.message_html, "text/html")
                email.send()
            else:
                send_mail(
                    subject=notification.subject,
                    message=notification.message,
                    from_email=from_email,
                    recipient_list=[notification.recipient_address],
                    fail_silently=False,
                )
            
            notification.provider = 'Django Email'
            return True
            
        except Exception as e:
            logger.exception(f"Email send error: {str(e)}")
            return False


class PushService:
    """Push notification service (Firebase, APNs)."""
    
    @staticmethod
    def send(notification):
        """Send push notification."""
        try:
            mock_mode = getattr(settings, 'PUSH_MOCK_MODE', True)
            
            if mock_mode:
                logger.info(
                    f"[MOCK PUSH] To device, Title: {notification.subject}, "
                    f"Body: {notification.message[:50]}..."
                )
                notification.provider = 'Mock Push'
                notification.provider_message_id = f"mock_push_{notification.id}"
                return True
            
            # Firebase Cloud Messaging integration would go here
            # from firebase_admin import messaging
            # message = messaging.Message(
            #     notification=messaging.Notification(
            #         title=notification.subject,
            #         body=notification.message,
            #     ),
            #     token=notification.recipient_address,
            # )
            # response = messaging.send(message)
            # notification.provider = 'Firebase'
            # notification.provider_message_id = response
            # return True
            
            return True
            
        except Exception as e:
            logger.exception(f"Push send error: {str(e)}")
            return False


class InAppService:
    """In-app notification service."""
    
    @staticmethod
    def send(notification):
        """
        Send in-app notification.
        Just marks as sent - notification is already in database.
        """
        try:
            # In-app notifications are just database records
            # They'll be fetched by the frontend
            notification.provider = 'In-App'
            logger.info(
                f"[IN-APP] Created for user {notification.recipient.email}: "
                f"{notification.message[:50]}..."
            )
            return True
            
        except Exception as e:
            logger.exception(f"In-app notification error: {str(e)}")
            return False


class WhatsAppService:
    """WhatsApp messaging service."""
    
    @staticmethod
    def send(notification):
        """Send WhatsApp message."""
        try:
            mock_mode = getattr(settings, 'WHATSAPP_MOCK_MODE', True)
            
            if mock_mode:
                logger.info(
                    f"[MOCK WHATSAPP] To: {notification.recipient_address}, "
                    f"Message: {notification.message[:50]}..."
                )
                notification.provider = 'Mock WhatsApp'
                notification.provider_message_id = f"mock_whatsapp_{notification.id}"
                return True
            
            # Twilio WhatsApp API integration would go here
            return True
            
        except Exception as e:
            logger.exception(f"WhatsApp send error: {str(e)}")
            return False


class AppointmentReminderService:
    """
    Service for sending appointment reminders.
    Integrates with appointment system.
    """
    
    @staticmethod
    def schedule_reminders_for_appointment(appointment):
        """
        Schedule all reminder notifications for an appointment.
        
        Args:
            appointment: Appointment object
        """
        from apps.appointments.models import Appointment
        
        patient_user = appointment.patient.user
        
        # Get user preferences
        try:
            prefs = patient_user.notification_preferences
        except NotificationPreference.DoesNotExist:
            prefs = NotificationPreference.objects.create(user=patient_user)
        
        # Appointment datetime
        from datetime import datetime
        appointment_datetime = datetime.combine(
            appointment.appointment_date,
            appointment.start_time
        )
        appointment_datetime = timezone.make_aware(appointment_datetime)
        
        # Template context
        context = {
            'patient_name': patient_user.get_full_name(),
            'doctor_name': appointment.provider.get_full_name(),
            'appointment_date': appointment.appointment_date.strftime('%B %d, %Y'),
            'appointment_time': appointment.start_time.strftime('%I:%M %p'),
            'facility_name': appointment.facility.name,
            'appointment_type': appointment.appointment_type.name,
        }
        
        reminders_created = []
        
        # 24 hours before
        if prefs.reminder_24h_before:
            scheduled_at = appointment_datetime - timedelta(hours=24)
            if scheduled_at > timezone.now():
                notification = NotificationService.create_notification(
                    recipient=patient_user,
                    channel='sms',
                    message='',  # Will be rendered from template
                    template_code='appointment_reminder_24h',
                    template_context=context,
                    priority='normal',
                    category='appointment',
                    scheduled_at=scheduled_at,
                    entity_type='appointment',
                    entity_id=appointment.id,
                    send_immediately=False
                )
                if notification:
                    reminders_created.append(notification)
        
        # 2 hours before
        if prefs.reminder_2h_before:
            scheduled_at = appointment_datetime - timedelta(hours=2)
            if scheduled_at > timezone.now():
                notification = NotificationService.create_notification(
                    recipient=patient_user,
                    channel='sms',
                    message='',
                    template_code='appointment_reminder_2h',
                    template_context=context,
                    priority='high',
                    category='appointment',
                    scheduled_at=scheduled_at,
                    entity_type='appointment',
                    entity_id=appointment.id,
                    send_immediately=False
                )
                if notification:
                    reminders_created.append(notification)
        
        # 30 minutes before
        if prefs.reminder_30min_before:
            scheduled_at = appointment_datetime - timedelta(minutes=30)
            if scheduled_at > timezone.now():
                notification = NotificationService.create_notification(
                    recipient=patient_user,
                    channel='push',
                    message='',
                    template_code='appointment_reminder_30min',
                    template_context=context,
                    priority='high',
                    category='appointment',
                    scheduled_at=scheduled_at,
                    entity_type='appointment',
                    entity_id=appointment.id,
                    send_immediately=False
                )
                if notification:
                    reminders_created.append(notification)
        
        logger.info(
            f"Scheduled {len(reminders_created)} reminders for appointment {appointment.id}"
        )
        
        return reminders_created
    
    @staticmethod
    def cancel_reminders_for_appointment(appointment):
        """Cancel all pending reminders for an appointment."""
        cancelled_count = Notification.objects.filter(
            entity_type='appointment',
            entity_id=appointment.id,
            status__in=['pending', 'queued'],
            is_active=True
        ).update(
            status='cancelled',
            is_active=False
        )
        
        logger.info(
            f"Cancelled {cancelled_count} reminders for appointment {appointment.id}"
        )
        
        return cancelled_count
