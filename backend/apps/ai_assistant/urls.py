"""URL configuration for AI Assistant app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ConversationViewSet,
    ChatMessageViewSet,
    ChatbotViewSet,
    TranslationViewSet,
    NotificationTemplateTranslationViewSet,
    MedicalKnowledgeViewSet
)

app_name = 'ai_assistant'

router = DefaultRouter()
router.register(r'conversations', ConversationViewSet, basename='conversation')
router.register(r'messages', ChatMessageViewSet, basename='message')
router.register(r'chatbot', ChatbotViewSet, basename='chatbot')
router.register(r'translation', TranslationViewSet, basename='translation')
router.register(r'template-translations', NotificationTemplateTranslationViewSet, basename='template-translation')
router.register(r'medical-knowledge', MedicalKnowledgeViewSet, basename='medical-knowledge')

urlpatterns = [
    path('', include(router.urls)),
]
