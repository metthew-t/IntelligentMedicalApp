"""
ML Data app configuration.
"""
from django.apps import AppConfig


class MlDataConfig(AppConfig):
    """
    Configuration for ML data collection and training app.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ml_data'
    verbose_name = 'ML Data & Training'
