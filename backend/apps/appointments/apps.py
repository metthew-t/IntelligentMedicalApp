"""
Appointments app configuration.
"""
from django.apps import AppConfig


class AppointmentsConfig(AppConfig):
    """
    Configuration for appointments app with AI-powered scheduling.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.appointments'
    verbose_name = 'Appointments & Smart Scheduling'
    
    def ready(self):
        """
        Import signal handlers when app is ready.
        """
        # TODO: Import signals for:
        # - Auto-generating reminders when appointment is created
        # - Triggering waitlist matching when appointment is cancelled
        # - Updating provider availability statistics
        # - Recalculating no-show risk scores
        pass
