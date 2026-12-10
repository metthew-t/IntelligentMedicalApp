"""
App configuration for medical_knowledge app.
"""
from django.apps import AppConfig


class MedicalKnowledgeConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.medical_knowledge'
    verbose_name = 'Medical Knowledge'
