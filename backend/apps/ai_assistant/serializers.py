"""Serializers for AI Assistant app."""

from rest_framework import serializers
from .models import (
    Conversation,
    ChatMessage,
    ChatbotIntent,
    TranslationCache,
    NotificationTemplateTranslation,
    MedicalKnowledgeEntry
)


class ChatMessageSerializer(serializers.ModelSerializer):
    """Serializer for chat messages."""
    
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'conversation', 'message', 'sender_type', 
            'intent', 'confidence_score', 'response_time_ms',
            'created_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'intent', 'confidence_score', 
            'response_time_ms'
        ]


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for conversations."""
    
    messages = ChatMessageSerializer(many=True, read_only=True)
    last_message_preview = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'user', 'patient', 'language', 'status',
            'started_at', 'ended_at', 'satisfaction_rating',
            'satisfaction_feedback', 'messages', 'last_message_preview'
        ]
        read_only_fields = ['id', 'started_at', 'ended_at']
    
    def get_last_message_preview(self, obj):
        """Get preview of last message."""
        last_message = obj.messages.order_by('-created_at').first()
        if last_message:
            return {
                'message': last_message.message[:100],
                'sender_type': last_message.sender_type,
                'created_at': last_message.created_at
            }
        return None


class ConversationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for conversation lists."""
    
    message_count = serializers.SerializerMethodField()
    last_message_at = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'user', 'patient', 'language', 'status',
            'started_at', 'ended_at', 'satisfaction_rating',
            'message_count', 'last_message_at'
        ]
    
    def get_message_count(self, obj):
        """Get total message count."""
        return obj.messages.count()
    
    def get_last_message_at(self, obj):
        """Get timestamp of last message."""
        last_message = obj.messages.order_by('-created_at').first()
        return last_message.created_at if last_message else None


class ChatbotIntentSerializer(serializers.ModelSerializer):
    """Serializer for chatbot intents."""
    
    class Meta:
        model = ChatbotIntent
        fields = [
            'id', 'name', 'description', 'patterns', 'responses',
            'required_parameters', 'action_type', 'is_active',
            'priority', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TranslationCacheSerializer(serializers.ModelSerializer):
    """Serializer for translation cache."""
    
    class Meta:
        model = TranslationCache
        fields = [
            'id', 'source_language', 'target_language',
            'source_text', 'translated_text', 'translation_provider',
            'confidence_score', 'created_at', 'last_accessed'
        ]
        read_only_fields = ['id', 'created_at', 'last_accessed']


class NotificationTemplateTranslationSerializer(serializers.ModelSerializer):
    """Serializer for notification template translations."""
    
    template_name = serializers.CharField(source='template.name', read_only=True)
    
    class Meta:
        model = NotificationTemplateTranslation
        fields = [
            'id', 'template', 'template_name', 'language',
            'subject', 'body_text', 'body_html',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MedicalKnowledgeEntrySerializer(serializers.ModelSerializer):
    """Serializer for medical knowledge entries."""
    
    class Meta:
        model = MedicalKnowledgeEntry
        fields = [
            'id', 'language', 'category', 'question', 'answer',
            'keywords', 'is_active', 'priority', 'view_count',
            'helpful_count', 'not_helpful_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'view_count',
            'helpful_count', 'not_helpful_count'
        ]


class ChatRequestSerializer(serializers.Serializer):
    """Serializer for incoming chat requests."""
    
    message = serializers.CharField(max_length=5000)
    conversation_id = serializers.UUIDField(required=False, allow_null=True)
    language = serializers.CharField(max_length=10, required=False, default='en')
    patient_id = serializers.UUIDField(required=False, allow_null=True)


class ChatResponseSerializer(serializers.Serializer):
    """Serializer for chat responses."""
    
    conversation_id = serializers.UUIDField()
    message = serializers.CharField()
    intent = serializers.CharField(allow_null=True)
    confidence_score = serializers.FloatField(allow_null=True)
    suggested_actions = serializers.ListField(
        child=serializers.DictField(),
        required=False
    )
    response_time_ms = serializers.IntegerField()


class TranslationRequestSerializer(serializers.Serializer):
    """Serializer for translation requests."""
    
    text = serializers.CharField(max_length=5000)
    source_language = serializers.CharField(max_length=10)
    target_language = serializers.CharField(max_length=10)
    use_cache = serializers.BooleanField(default=True)


class TranslationResponseSerializer(serializers.Serializer):
    """Serializer for translation responses."""
    
    translated_text = serializers.CharField()
    source_language = serializers.CharField()
    target_language = serializers.CharField()
    provider = serializers.CharField()
    cached = serializers.BooleanField()
