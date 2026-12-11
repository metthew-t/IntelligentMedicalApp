"""Admin configuration for AI Assistant app."""

from django.contrib import admin
from .models import (
    Conversation,
    ChatMessage,
    ChatbotIntent,
    TranslationCache,
    NotificationTemplateTranslation,
    MedicalKnowledgeEntry
)


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    """Admin for Conversation model."""
    
    list_display = ['id', 'user', 'language', 'status', 'started_at', 'user_satisfaction']
    list_filter = ['status', 'language', 'started_at', 'channel']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['started_at', 'ended_at', 'last_activity_at']
    date_hierarchy = 'started_at'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    """Admin for ChatMessage model."""
    
    list_display = ['id', 'conversation', 'sender_type', 'message_preview', 'detected_intent', 'created_at']
    list_filter = ['sender_type', 'created_at', 'is_voice']
    search_fields = ['message_text', 'detected_intent']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def message_preview(self, obj):
        """Show message preview."""
        return obj.message_text[:50] + '...' if len(obj.message_text) > 50 else obj.message_text
    message_preview.short_description = 'Message'


@admin.register(ChatbotIntent)
class ChatbotIntentAdmin(admin.ModelAdmin):
    """Admin for ChatbotIntent model."""
    
    list_display = ['name', 'display_name', 'category', 'is_active', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'display_name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(TranslationCache)
class TranslationCacheAdmin(admin.ModelAdmin):
    """Admin for TranslationCache model."""
    
    list_display = ['source_language', 'target_language', 'text_preview', 'translation_provider', 'created_at']
    list_filter = ['source_language', 'target_language', 'translation_provider']
    search_fields = ['source_text', 'translated_text']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def text_preview(self, obj):
        """Show text preview."""
        return obj.source_text[:50] + '...' if len(obj.source_text) > 50 else obj.source_text
    text_preview.short_description = 'Source Text'


@admin.register(NotificationTemplateTranslation)
class NotificationTemplateTranslationAdmin(admin.ModelAdmin):
    """Admin for NotificationTemplateTranslation model."""
    
    list_display = ['template', 'language', 'subject', 'created_at']
    list_filter = ['language', 'created_at']
    search_fields = ['subject', 'body_text']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(MedicalKnowledgeEntry)
class MedicalKnowledgeEntryAdmin(admin.ModelAdmin):
    """Admin for MedicalKnowledgeEntry model."""
    
    list_display = ['question_preview', 'category', 'code', 'view_count']
    list_filter = ['category', 'reviewed_by_medical_professional']
    search_fields = ['code']
    readonly_fields = ['view_count', 'helpful_count', 'not_helpful_count', 'created_at', 'updated_at']
    
    def question_preview(self, obj):
        """Show question preview."""
        # Get English title/question from JSON content
        content_en = obj.content.get('en', {})
        question = content_en.get('question', content_en.get('title', obj.code))
        return question[:50] + '...' if len(question) > 50 else question
    question_preview.short_description = 'Question'
