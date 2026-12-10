"""
App configuration for ml_governance app.
"""
from django.apps import AppConfig


class MlGovernanceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ml_governance'
    verbose_name = 'ML Governance'
