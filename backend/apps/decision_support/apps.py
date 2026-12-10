"""
App configuration for decision_support app.
"""
from django.apps import AppConfig


class DecisionSupportConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.decision_support'
    verbose_name = 'Decision Support'
