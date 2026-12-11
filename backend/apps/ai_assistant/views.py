"""Views for AI Assistant app."""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Count, Q
from drf_spectacular.utils import extend_schema, OpenApiParameter
import time

from .models import (
    Conversation,
    ChatMessage,
    ChatbotIntent,
    TranslationCache,
    NotificationTemplateTranslation,
    MedicalKnowledgeEntry
)
from .serializers import (
    ConversationSerializer,
    ConversationListSerializer,
    ChatMessageSerializer,
    ChatbotIntentSerializer,
    TranslationCacheSerializer,
    NotificationTemplateTranslationSerializer,
    MedicalKnowledgeEntrySerializer,
    ChatRequestSerializer,
    ChatResponseSerializer,
    TranslationRequestSerializer,
    TranslationResponseSerializer
)
from .chatbot_service import ChatbotService
from .translation_service import TranslationService


class ConversationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing conversations."""
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ConversationListSerializer
        return ConversationSerializer
    
    def get_queryset(self):
        """Filter conversations by user."""
        user = self.request.user
        queryset = Conversation.objects.select_related('user', 'patient')
        
        # Admins can see all conversations
        if user.is_staff:
            return queryset
        
        # Regular users see their own conversations
        return queryset.filter(user=user)
    
    @action(detail=True, methods=['post'])
    def end_conversation(self, request, pk=None):
        """End a conversation."""
        conversation = self.get_object()
        conversation.status = 'ended'
        conversation.ended_at = timezone.now()
        conversation.save()
        
        serializer = self.get_serializer(conversation)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def rate_conversation(self, request, pk=None):
        """Rate a conversation."""
        conversation = self.get_object()
        
        rating = request.data.get('rating')
        feedback = request.data.get('feedback', '')
        
        if rating is None or not (1 <= int(rating) <= 5):
            return Response(
                {'error': 'Rating must be between 1 and 5'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        conversation.satisfaction_rating = rating
        conversation.satisfaction_feedback = feedback
        conversation.save()
        
        serializer = self.get_serializer(conversation)
        return Response(serializer.data)


class ChatMessageViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing chat messages."""
    
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter messages by user's conversations."""
        user = self.request.user
        
        if user.is_staff:
            return ChatMessage.objects.select_related('conversation')
        
        return ChatMessage.objects.filter(
            conversation__user=user
        ).select_related('conversation')


class ChatbotViewSet(viewsets.ViewSet):
    """ViewSet for chatbot interactions."""
    
    permission_classes = [IsAuthenticated]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.chatbot_service = ChatbotService()
    
    @extend_schema(
        request=ChatRequestSerializer,
        responses={200: ChatResponseSerializer}
    )
    @action(detail=False, methods=['post'])
    def chat(self, request):
        """Send a message to the chatbot."""
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        message = serializer.validated_data['message']
        conversation_id = serializer.validated_data.get('conversation_id')
        language = serializer.validated_data.get('language', 'en')
        patient_id = serializer.validated_data.get('patient_id')
        
        start_time = time.time()
        
        # Get or create conversation
        if conversation_id:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id,
                    user=request.user
                )
            except Conversation.DoesNotExist:
                return Response(
                    {'error': 'Conversation not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            conversation = Conversation.objects.create(
                user=request.user,
                patient_id=patient_id,
                language=language,
                status='active'
            )
        
        # Save user message
        user_message = ChatMessage.objects.create(
            conversation=conversation,
            message=message,
            sender_type='user'
        )
        
        # Get bot response
        response_data = self.chatbot_service.process_message(
            message=message,
            language=language,
            user=request.user,
            conversation=conversation
        )
        
        # Calculate response time
        response_time_ms = int((time.time() - start_time) * 1000)
        
        # Save bot message
        bot_message = ChatMessage.objects.create(
            conversation=conversation,
            message=response_data['response'],
            sender_type='bot',
            intent=response_data.get('intent'),
            confidence_score=response_data.get('confidence'),
            response_time_ms=response_time_ms
        )
        
        return Response({
            'conversation_id': conversation.id,
            'message': response_data['response'],
            'intent': response_data.get('intent'),
            'confidence_score': response_data.get('confidence'),
            'suggested_actions': response_data.get('suggested_actions', []),
            'response_time_ms': response_time_ms
        })
    
    @action(detail=False, methods=['get'])
    def intents(self, request):
        """List available chatbot intents."""
        intents = ChatbotIntent.objects.filter(is_active=True)
        serializer = ChatbotIntentSerializer(intents, many=True)
        return Response(serializer.data)


class TranslationViewSet(viewsets.ViewSet):
    """ViewSet for translation services."""
    
    permission_classes = [IsAuthenticated]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.translation_service = TranslationService()
    
    @extend_schema(
        request=TranslationRequestSerializer,
        responses={200: TranslationResponseSerializer}
    )
    @action(detail=False, methods=['post'])
    def translate(self, request):
        """Translate text between languages."""
        serializer = TranslationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        text = serializer.validated_data['text']
        source_lang = serializer.validated_data['source_language']
        target_lang = serializer.validated_data['target_language']
        use_cache = serializer.validated_data.get('use_cache', True)
        
        # Check cache first if enabled
        cached = False
        if use_cache:
            cache_entry = TranslationCache.objects.filter(
                source_language=source_lang,
                target_language=target_lang,
                source_text=text
            ).first()
            
            if cache_entry:
                cache_entry.last_accessed = timezone.now()
                cache_entry.save()
                
                return Response({
                    'translated_text': cache_entry.translated_text,
                    'source_language': source_lang,
                    'target_language': target_lang,
                    'provider': cache_entry.translation_provider,
                    'cached': True
                })
        
        # Translate
        translated_text = self.translation_service.translate(
            text=text,
            target_language=target_lang,
            source_language=source_lang
        )
        
        # Cache the translation
        if use_cache:
            TranslationCache.objects.create(
                source_language=source_lang,
                target_language=target_lang,
                source_text=text,
                translated_text=translated_text,
                translation_provider=self.translation_service.provider
            )
        
        return Response({
            'translated_text': translated_text,
            'source_language': source_lang,
            'target_language': target_lang,
            'provider': self.translation_service.provider,
            'cached': False
        })
    
    @action(detail=False, methods=['get'])
    def supported_languages(self, request):
        """List supported languages."""
        from django.conf import settings
        
        languages = [
            {'code': code, 'name': name}
            for code, name in settings.LANGUAGES
        ]
        
        return Response({
            'languages': languages,
            'rtl_languages': getattr(settings, 'RTL_LANGUAGES', [])
        })


class NotificationTemplateTranslationViewSet(viewsets.ModelViewSet):
    """ViewSet for notification template translations."""
    
    serializer_class = NotificationTemplateTranslationSerializer
    permission_classes = [IsAuthenticated]
    queryset = NotificationTemplateTranslation.objects.select_related('template')
    
    def get_queryset(self):
        """Filter by language if specified."""
        queryset = super().get_queryset()
        
        language = self.request.query_params.get('language')
        if language:
            queryset = queryset.filter(language=language)
        
        template_id = self.request.query_params.get('template_id')
        if template_id:
            queryset = queryset.filter(template_id=template_id)
        
        return queryset


class MedicalKnowledgeViewSet(viewsets.ModelViewSet):
    """ViewSet for medical knowledge entries."""
    
    serializer_class = MedicalKnowledgeEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by language and category."""
        queryset = MedicalKnowledgeEntry.objects.filter(is_active=True)
        
        language = self.request.query_params.get('language', 'en')
        queryset = queryset.filter(language=language)
        
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(question__icontains=search) |
                Q(answer__icontains=search) |
                Q(keywords__icontains=search)
            )
        
        return queryset.order_by('-priority', '-view_count')
    
    @action(detail=True, methods=['post'])
    def mark_helpful(self, request, pk=None):
        """Mark entry as helpful."""
        entry = self.get_object()
        entry.helpful_count += 1
        entry.save()
        
        serializer = self.get_serializer(entry)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_not_helpful(self, request, pk=None):
        """Mark entry as not helpful."""
        entry = self.get_object()
        entry.not_helpful_count += 1
        entry.save()
        
        serializer = self.get_serializer(entry)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        """Increment view count when retrieving."""
        instance = self.get_object()
        instance.view_count += 1
        instance.save()
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
