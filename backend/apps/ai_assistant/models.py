"""
AI Assistant and Chatbot models.

Supports:
- Multilingual chatbot conversations
- Intent detection and NLU
- Voice recognition and synthesis
- Translation caching
- Medical AI assistance
"""
import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings
from apps.core.models import BaseModel


class Conversation(BaseModel):
    """
    Chat conversation session.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # User
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='ai_conversations'
    )
    
    # Language
    language = models.CharField(
        max_length=5,
        choices=settings.LANGUAGES,
        default='en'
    )
    
    # Session tracking
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    last_activity_at = models.DateTimeField(auto_now=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('closed', 'Closed'),
            ('abandoned', 'Abandoned'),
        ],
        default='active'
    )
    
    # Context
    context = models.JSONField(
        default=dict,
        help_text="Conversation context and state"
    )
    
    # Channel
    channel = models.CharField(
        max_length=20,
        choices=[
            ('web', 'Web Chat'),
            ('mobile', 'Mobile App'),
            ('whatsapp', 'WhatsApp'),
            ('sms', 'SMS'),
            ('voice', 'Voice Call'),
        ],
        default='web'
    )
    
    # Satisfaction
    user_satisfaction = models.IntegerField(
        null=True,
        blank=True,
        help_text="User satisfaction rating (1-5)"
    )
    user_feedback = models.TextField(blank=True)
    
    class Meta:
        db_table = 'ai_conversation'
        verbose_name = 'AI Conversation'
        verbose_name_plural = 'AI Conversations'
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['user', 'started_at']),
            models.Index(fields=['status', 'language']),
        ]
    
    def __str__(self):
        return f"Conversation {self.id} - {self.user.get_full_name()} ({self.language})"
    
    def end_conversation(self):
        """Mark conversation as ended."""
        self.status = 'closed'
        self.ended_at = timezone.now()
        self.save(update_fields=['status', 'ended_at'])


class ChatMessage(BaseModel):
    """
    Individual chat message in a conversation.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    
    # Message content
    sender_type = models.CharField(
        max_length=20,
        choices=[
            ('user', 'User'),
            ('ai', 'AI Assistant'),
            ('system', 'System'),
        ]
    )
    message_text = models.TextField()
    message_language = models.CharField(max_length=5)
    
    # Intent & NLU
    detected_intent = models.CharField(
        max_length=100,
        blank=True,
        help_text="Detected user intent"
    )
    intent_confidence = models.FloatField(
        null=True,
        blank=True,
        help_text="Confidence score for detected intent (0-1)"
    )
    entities = models.JSONField(
        default=dict,
        help_text="Extracted entities from message"
    )
    
    # AI Response
    ai_model = models.CharField(
        max_length=50,
        blank=True,
        help_text="AI model used for response"
    )
    response_time_ms = models.IntegerField(
        null=True,
        blank=True,
        help_text="Response generation time in milliseconds"
    )
    
    # Voice
    is_voice = models.BooleanField(default=False)
    audio_url = models.URLField(blank=True)
    transcription_confidence = models.FloatField(null=True, blank=True)
    
    # Metadata
    metadata = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'ai_chat_message'
        verbose_name = 'Chat Message'
        verbose_name_plural = 'Chat Messages'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender_type', 'created_at']),
        ]
    
    def __str__(self):
        preview = self.message_text[:50]
        return f"{self.sender_type}: {preview}..."


class ChatbotIntent(BaseModel):
    """
    Supported chatbot intents and responses.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Intent identification
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="e.g., book_appointment, check_lab_results"
    )
    display_name = models.CharField(max_length=255)
    description = models.TextField()
    
    # Category
    category = models.CharField(
        max_length=50,
        choices=[
            ('appointment', 'Appointment Management'),
            ('medical', 'Medical Information'),
            ('lab', 'Lab & Imaging'),
            ('prescription', 'Prescription & Medication'),
            ('billing', 'Billing & Insurance'),
            ('emergency', 'Emergency'),
            ('general', 'General Inquiry'),
        ],
        default='general'
    )
    
    # Training data (multilingual)
    training_phrases = models.JSONField(
        help_text="Training phrases by language: {'en': [...], 'am': [...]}"
    )
    
    # Response templates (multilingual)
    response_templates = models.JSONField(
        help_text="Response templates by language"
    )
    
    # Parameters/Entities required
    required_parameters = models.JSONField(
        default=list,
        help_text="List of required parameters to fulfill intent"
    )
    
    # Action
    action_type = models.CharField(
        max_length=50,
        choices=[
            ('text_response', 'Text Response Only'),
            ('api_call', 'Call API'),
            ('redirect', 'Redirect to Feature'),
            ('escalate', 'Escalate to Human'),
        ],
        default='text_response'
    )
    action_config = models.JSONField(default=dict)
    
    # Status
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=100)
    
    class Meta:
        db_table = 'ai_chatbot_intent'
        verbose_name = 'Chatbot Intent'
        verbose_name_plural = 'Chatbot Intents'
        ordering = ['category', 'priority', 'name']
    
    def __str__(self):
        return f"{self.display_name} ({self.name})"


class TranslationCache(BaseModel):
    """
    Cache for translated content to reduce API costs.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Source
    source_text = models.TextField()
    source_language = models.CharField(max_length=5)
    
    # Target
    target_language = models.CharField(max_length=5)
    translated_text = models.TextField()
    
    # Metadata
    translation_provider = models.CharField(
        max_length=50,
        choices=[
            ('google', 'Google Translate'),
            ('deepl', 'DeepL'),
            ('custom', 'Custom Model'),
            ('professional', 'Professional Translation'),
        ]
    )
    confidence_score = models.FloatField(null=True, blank=True)
    
    # Usage tracking
    usage_count = models.IntegerField(default=0)
    last_used_at = models.DateTimeField(auto_now=True)
    
    # Quality
    is_verified = models.BooleanField(
        default=False,
        help_text="Translation verified by human"
    )
    verified_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_translations'
    )
    
    class Meta:
        db_table = 'ai_translation_cache'
        verbose_name = 'Translation Cache'
        verbose_name_plural = 'Translation Cache'
        unique_together = ['source_text', 'source_language', 'target_language']
        indexes = [
            models.Index(fields=['source_language', 'target_language']),
            models.Index(fields=['translation_provider']),
        ]
    
    def __str__(self):
        return f"{self.source_language} -> {self.target_language}"


class NotificationTemplateTranslation(BaseModel):
    """
    Translated notification templates.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    template = models.ForeignKey(
        'notifications.NotificationTemplate',
        on_delete=models.CASCADE,
        related_name='translations'
    )
    
    language = models.CharField(
        max_length=5,
        choices=settings.LANGUAGES
    )
    
    # Translated content
    subject = models.CharField(max_length=255)
    body_text = models.TextField()
    body_html = models.TextField(blank=True)
    
    # Translation metadata
    translated_by = models.CharField(
        max_length=50,
        choices=[
            ('auto', 'Automated Translation'),
            ('professional', 'Professional Translator'),
            ('native_speaker', 'Native Speaker'),
        ],
        default='auto'
    )
    
    reviewed = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_translations'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'ai_notification_template_translation'
        verbose_name = 'Notification Template Translation'
        verbose_name_plural = 'Notification Template Translations'
        unique_together = ['template', 'language']
        indexes = [
            models.Index(fields=['template', 'language']),
        ]
    
    def __str__(self):
        return f"{self.template.name} ({self.get_language_display()})"


class MedicalKnowledgeEntry(BaseModel):
    """
    Medical knowledge base for AI assistant (multilingual).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Identification
    code = models.CharField(max_length=100, unique=True)
    
    # Category
    category = models.CharField(
        max_length=50,
        choices=[
            ('symptom', 'Symptom'),
            ('disease', 'Disease/Condition'),
            ('medication', 'Medication'),
            ('procedure', 'Medical Procedure'),
            ('first_aid', 'First Aid'),
            ('general', 'General Health'),
        ]
    )
    
    # Content (multilingual JSON)
    content = models.JSONField(
        help_text="Content by language: {'en': {...}, 'am': {...}}"
    )
    
    # Keywords for search (multilingual)
    keywords = models.JSONField(
        help_text="Keywords by language for search"
    )
    
    # Related conditions/medications
    related_entries = models.ManyToManyField(
        'self',
        blank=True,
        symmetrical=True
    )
    
    # Medical accuracy
    reviewed_by_medical_professional = models.BooleanField(default=False)
    last_medical_review = models.DateField(null=True, blank=True)
    
    # Usage
    view_count = models.IntegerField(default=0)
    helpful_count = models.IntegerField(default=0)
    not_helpful_count = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'ai_medical_knowledge'
        verbose_name = 'Medical Knowledge Entry'
        verbose_name_plural = 'Medical Knowledge Base'
        ordering = ['category', 'code']
    
    def __str__(self):
        return f"{self.code} ({self.category})"
