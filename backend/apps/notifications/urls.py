"""
Notifications URL configuration.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    NotificationTemplateViewSet,
    NotificationViewSet,
    MessageViewSet,
    NotificationPreferenceViewSet
)

router = DefaultRouter()
router.register(r'templates', NotificationTemplateViewSet, basename='notification-templates')
router.register(r'notifications', NotificationViewSet, basename='notifications')
router.register(r'messages', MessageViewSet, basename='messages')
router.register(r'preferences', NotificationPreferenceViewSet, basename='notification-preferences')

urlpatterns = [
    path('', include(router.urls)),
]
