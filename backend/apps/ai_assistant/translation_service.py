"""
Translation service for multilingual support.

Supports multiple translation providers with caching.
"""
import hashlib
import logging
from django.conf import settings
from django.core.cache import cache
from .models import TranslationCache

logger = logging.getLogger(__name__)


class TranslationService:
    """
    Unified translation service with caching and fallback.
    """
    
    SUPPORTED_LANGUAGES = ['en', 'am', 'om', 'ti', 'ar', 'so']
    
    def __init__(self, provider=None):
        """
        Initialize translation service.
        
        Args:
            provider: 'google', 'deepl', 'custom', or None (auto-select)
        """
        self.provider = provider or settings.TRANSLATION_SERVICE
        self.cache_enabled = settings.TRANSLATION_CACHE_ENABLED
        self.cache_ttl = settings.TRANSLATION_CACHE_TTL
    
    def translate(self, text, target_language, source_language='auto'):
        """
        Translate text to target language.
        
        Args:
            text: Text to translate
            target_language: Target language code
            source_language: Source language code (auto-detect if 'auto')
        
        Returns:
            str: Translated text
        """
        if not text or not text.strip():
            return text
        
        # If source and target are same, return original
        if source_language == target_language:
            return text
        
        # Check cache first
        if self.cache_enabled:
            cached = self._get_from_cache(text, source_language, target_language)
            if cached:
                logger.info(f"Translation cache hit: {source_language} -> {target_language}")
                return cached
        
        # Translate
        try:
            if self.provider == 'google':
                translated = self._translate_google(text, target_language, source_language)
            elif self.provider == 'deepl':
                translated = self._translate_deepl(text, target_language, source_language)
            elif self.provider == 'custom':
                translated = self._translate_custom(text, target_language, source_language)
            else:
                # Mock translation for now
                translated = self._translate_mock(text, target_language, source_language)
            
            # Store in cache
            if self.cache_enabled and translated:
                self._store_in_cache(text, source_language, target_language, translated)
            
            return translated
        
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            return text  # Return original on failure
    
    def _get_from_cache(self, text, source_lang, target_lang):
        """Get translation from cache."""
        # Try memory cache first (fast)
        cache_key = self._make_cache_key(text, source_lang, target_lang)
        cached = cache.get(cache_key)
        if cached:
            return cached
        
        # Try database cache
        try:
            translation = TranslationCache.objects.get(
                source_text=text,
                source_language=source_lang,
                target_language=target_lang
            )
            # Update usage
            translation.usage_count += 1
            translation.save(update_fields=['usage_count', 'last_used_at'])
            
            # Store in memory cache for faster future access
            cache.set(cache_key, translation.translated_text, self.cache_ttl)
            
            return translation.translated_text
        except TranslationCache.DoesNotExist:
            return None
    
    def _store_in_cache(self, text, source_lang, target_lang, translated):
        """Store translation in cache."""
        # Store in memory cache
        cache_key = self._make_cache_key(text, source_lang, target_lang)
        cache.set(cache_key, translated, self.cache_ttl)
        
        # Store in database cache
        try:
            TranslationCache.objects.update_or_create(
                source_text=text,
                source_language=source_lang,
                target_language=target_lang,
                defaults={
                    'translated_text': translated,
                    'translation_provider': self.provider,
                    'usage_count': 1,
                }
            )
        except Exception as e:
            logger.error(f"Failed to store translation in database: {e}")
    
    def _make_cache_key(self, text, source_lang, target_lang):
        """Generate cache key for translation."""
        text_hash = hashlib.md5(text.encode()).hexdigest()
        return f"translation:{source_lang}:{target_lang}:{text_hash}"
    
    def _translate_google(self, text, target_lang, source_lang):
        """
        Translate using Google Translate API.
        """
        # Google Translate integration
        # pip install google-cloud-translate
        
        try:
            from google.cloud import translate_v2 as translate
            
            client = translate.Client()
            
            result = client.translate(
                text,
                target_language=target_lang,
                source_language=source_lang if source_lang != 'auto' else None
            )
            
            return result['translatedText']
        
        except ImportError:
            logger.warning("Google Translate library not installed")
            return self._translate_mock(text, target_lang, source_lang)
        except Exception as e:
            logger.error(f"Google Translate error: {e}")
            return self._translate_mock(text, target_lang, source_lang)
    
    def _translate_deepl(self, text, target_lang, source_lang):
        """
        Translate using DeepL API.
        """
        # DeepL integration
        # pip install deepl
        
        try:
            import deepl
            
            translator = deepl.Translator(settings.DEEPL_API_KEY)
            
            result = translator.translate_text(
                text,
                target_lang=target_lang.upper(),
                source_lang=source_lang.upper() if source_lang != 'auto' else None
            )
            
            return str(result)
        
        except ImportError:
            logger.warning("DeepL library not installed")
            return self._translate_mock(text, target_lang, source_lang)
        except Exception as e:
            logger.error(f"DeepL error: {e}")
            return self._translate_mock(text, target_lang, source_lang)
    
    def _translate_custom(self, text, target_lang, source_lang):
        """
        Translate using custom trained models.
        """
        # Custom model integration
        # Using Hugging Face transformers or custom models
        
        try:
            from transformers import MarianMTModel, MarianTokenizer
            
            model_name = f"Helsinki-NLP/opus-mt-{source_lang}-{target_lang}"
            tokenizer = MarianTokenizer.from_pretrained(model_name)
            model = MarianMTModel.from_pretrained(model_name)
            
            translated = model.generate(**tokenizer(text, return_tensors="pt", padding=True))
            return tokenizer.decode(translated[0], skip_special_tokens=True)
        
        except Exception as e:
            logger.error(f"Custom translation error: {e}")
            return self._translate_mock(text, target_lang, source_lang)
    
    def _translate_mock(self, text, target_lang, source_lang):
        """
        Mock translation for development/testing.
        Returns prefixed text to show translation was attempted.
        """
        lang_names = {
            'en': 'English',
            'am': 'Amharic',
            'om': 'Oromo',
            'ti': 'Tigrinya',
            'ar': 'Arabic',
            'so': 'Somali',
        }
        
        lang_name = lang_names.get(target_lang, target_lang)
        return f"[{lang_name}] {text}"
    
    def translate_notification(self, template_code, variables, target_language):
        """
        Translate notification template with variables.
        
        Args:
            template_code: Notification template code
            variables: Dictionary of variables
            target_language: Target language code
        
        Returns:
            tuple: (subject, body_text, body_html)
        """
        from apps.notifications.models import NotificationTemplate
        from .models import NotificationTemplateTranslation
        
        try:
            template = NotificationTemplate.objects.get(code=template_code)
            
            # Try to get pre-translated template
            try:
                translation = NotificationTemplateTranslation.objects.get(
                    template=template,
                    language=target_language
                )
                subject = translation.subject
                body_text = translation.body_text
                body_html = translation.body_html
            except NotificationTemplateTranslation.DoesNotExist:
                # Translate on-the-fly
                subject = self.translate(template.subject, target_language)
                body_text = self.translate(template.body_text, target_language)
                body_html = self.translate(template.body_html, target_language) if template.body_html else ''
            
            # Substitute variables
            for key, value in variables.items():
                placeholder = f"{{{{{key}}}}}"
                subject = subject.replace(placeholder, str(value))
                body_text = body_text.replace(placeholder, str(value))
                body_html = body_html.replace(placeholder, str(value))
            
            return subject, body_text, body_html
        
        except Exception as e:
            logger.error(f"Notification translation failed: {e}")
            # Fallback to English
            return template.render(variables)


# Singleton instance
_translation_service = None

def get_translation_service():
    """Get singleton translation service instance."""
    global _translation_service
    if _translation_service is None:
        _translation_service = TranslationService()
    return _translation_service
