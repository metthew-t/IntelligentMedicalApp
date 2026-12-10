"""
Telemedicine app configuration.
"""
from django.apps import AppConfig


class TelemedicineConfig(AppConfig):
    """Configuration for Telemedicine app."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.telemedicine'
    verbose_name = 'Telemedicine'
    
    def ready(self):
        """Import signal handlers when app is ready."""
        pass  # Signals will be added if needed
