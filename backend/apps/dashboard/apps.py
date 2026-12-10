"""
Dashboard app configuration.
"""
from django.apps import AppConfig


class DashboardConfig(AppConfig):
    """Configuration for Dashboard app."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.dashboard'
    verbose_name = 'Executive Dashboard'
    
    def ready(self):
        """Import signal handlers when app is ready."""
        pass  # Signals will be added later for real-time updates
