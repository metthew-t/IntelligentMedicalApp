"""
AI Chatbot service for multilingual conversation.

Supports intent detection, entity extraction, and response generation.
"""
import logging
import time
from django.conf import settings
from .models import Conversation, ChatMessage, ChatbotIntent
from .translation_service import get_translation_service

logger = logging.getLogger(__name__)


class ChatbotService:
    """
    Multilingual AI chatbot service.
    """
    
    def __init__(self):
        self.translation_service = get_translation_service()
    
    def start_conversation(self, user, language='en', channel='web'):
        """
        Start a new conversation.
        
        Args:
            user: User object
            language: Conversation language
            channel: Communication channel
        
        Returns:
            Conversation object
        """
        conversation = Conversation.objects.create(
            user=user,
            language=language,
            channel=channel,
            status='active'
        )
        
        # Send welcome message
        welcome_message = self._get_welcome_message(language)
        self.add_message(conversation, 'ai', welcome_message, language)
        
        logger.info(f"Started conversation {conversation.id} for user {user.id} in {language}")
        
        return conversation
    
    def add_message(self, conversation, sender_type, message_text, language=None):
        """
        Add a message to conversation.
        
        Args:
            conversation: Conversation object
            sender_type: 'user', 'ai', or 'system'
            message_text: Message text
            language: Message language (defaults to conversation language)
        
        Returns:
            ChatMessage object
        """
        if language is None:
            language = conversation.language
        
        message = ChatMessage.objects.create(
            conversation=conversation,
            sender_type=sender_type,
            message_text=message_text,
            message_language=language
        )
        
        return message
    
    def process_user_message(self, conversation, message_text, is_voice=False):
        """
        Process user message and generate AI response.
        
        Args:
            conversation: Conversation object
            message_text: User's message
            is_voice: Whether message is from voice input
        
        Returns:
            tuple: (user_message, ai_message)
        """
        start_time = time.time()
        
        # Store user message
        user_message = self.add_message(
            conversation,
            'user',
            message_text,
            conversation.language
        )
        user_message.is_voice = is_voice
        user_message.save(update_fields=['is_voice'])
        
        # Detect intent and entities
        intent_data = self._detect_intent(message_text, conversation.language)
        user_message.detected_intent = intent_data['intent']
        user_message.intent_confidence = intent_data['confidence']
        user_message.entities = intent_data['entities']
        user_message.save(update_fields=['detected_intent', 'intent_confidence', 'entities'])
        
        # Generate response
        response_text = self._generate_response(
            conversation,
            intent_data,
            message_text
        )
        
        # Create AI response message
        response_time = int((time.time() - start_time) * 1000)
        ai_message = self.add_message(
            conversation,
            'ai',
            response_text,
            conversation.language
        )
        ai_message.ai_model = 'gpt-4' if settings.CHATBOT_ENABLED else 'rule-based'
        ai_message.response_time_ms = response_time
        ai_message.save(update_fields=['ai_model', 'response_time_ms'])
        
        logger.info(f"Processed message in {response_time}ms, intent: {intent_data['intent']}")
        
        return user_message, ai_message
    
    def _detect_intent(self, message, language):
        """
        Detect user intent from message.
        
        Returns:
            dict: {'intent': str, 'confidence': float, 'entities': dict}
        """
        message_lower = message.lower()
        
        # Translate to English if needed for better intent matching
        if language != 'en':
            message_en = self.translation_service.translate(message, 'en', language)
            message_lower_en = message_en.lower()
        else:
            message_lower_en = message_lower
        
        # Simple rule-based intent detection
        # In production, use Rasa or OpenAI for better accuracy
        
        intents = {
            'book_appointment': [
                'book', 'appointment', 'schedule', 'reserve', 'make appointment',
                'ቀጠሮ', 'መያዝ',  # Amharic
                'beellama',  # Oromo
            ],
            'check_appointment': [
                'check', 'view', 'see', 'my appointment', 'appointment status',
                'ቀጠሮ', 'መመልከት',
            ],
            'cancel_appointment': [
                'cancel', 'delete', 'remove', 'appointment',
                'መሰረዝ',
            ],
            'lab_results': [
                'lab', 'test', 'result', 'blood test', 'x-ray',
                'ምርመራ', 'ውጤት',
            ],
            'prescription': [
                'prescription', 'medication', 'medicine', 'drug', 'refill',
                'መድሃኒት', 'ማዘዣ',
            ],
            'symptoms': [
                'symptom', 'sick', 'pain', 'fever', 'headache', 'cough',
                'ምልክት', 'ህመም',
            ],
            'emergency': [
                'emergency', 'urgent', 'help', 'critical', '911',
                'አደጋ', 'አስቸኳይ',
            ],
            'billing': [
                'bill', 'payment', 'cost', 'price', 'insurance',
                'ክፍያ', 'ዋጋ',
            ],
        }
        
        # Check for keyword matches
        detected = None
        confidence = 0.0
        
        for intent_name, keywords in intents.items():
            for keyword in keywords:
                if keyword in message_lower or keyword in message_lower_en:
                    detected = intent_name
                    confidence = 0.8
                    break
            if detected:
                break
        
        if not detected:
            detected = 'general_inquiry'
            confidence = 0.5
        
        # Extract entities (simple keyword extraction)
        entities = self._extract_entities(message, detected)
        
        return {
            'intent': detected,
            'confidence': confidence,
            'entities': entities
        }
    
    def _extract_entities(self, message, intent):
        """
        Extract entities from message based on intent.
        
        Returns:
            dict: Extracted entities
        """
        entities = {}
        
        # Simple entity extraction
        # In production, use NER (Named Entity Recognition)
        
        # Extract dates
        date_keywords = ['today', 'tomorrow', 'next week', 'monday', 'tuesday']
        for keyword in date_keywords:
            if keyword in message.lower():
                entities['date'] = keyword
                break
        
        # Extract doctor names
        if 'dr.' in message.lower() or 'doctor' in message.lower():
            # Simple extraction - in production use NER
            words = message.split()
            for i, word in enumerate(words):
                if word.lower() in ['dr.', 'doctor'] and i + 1 < len(words):
                    entities['doctor'] = words[i + 1]
                    break
        
        return entities
    
    def _generate_response(self, conversation, intent_data, user_message):
        """
        Generate AI response based on intent.
        
        Returns:
            str: Response text in conversation language
        """
        intent = intent_data['intent']
        language = conversation.language
        
        # Try to get predefined response from ChatbotIntent
        try:
            intent_obj = ChatbotIntent.objects.get(name=intent, is_active=True)
            templates = intent_obj.response_templates.get(language, {})
            
            if templates:
                # Use first template (in production, vary responses)
                response = templates[0] if isinstance(templates, list) else templates
                
                # Substitute entities
                for key, value in intent_data['entities'].items():
                    placeholder = f"{{{{{key}}}}}"
                    response = response.replace(placeholder, str(value))
                
                return response
        
        except ChatbotIntent.DoesNotExist:
            pass
        
        # Fallback to rule-based responses
        responses = self._get_fallback_responses(intent, language)
        
        # If GPT is enabled, use it for more natural responses
        if settings.CHATBOT_ENABLED and settings.OPENAI_API_KEY:
            try:
                response = self._generate_gpt_response(conversation, user_message, intent)
                return response
            except Exception as e:
                logger.error(f"GPT response failed: {e}")
        
        return responses.get(language, responses['en'])
    
    def _generate_gpt_response(self, conversation, user_message, intent):
        """
        Generate response using OpenAI GPT.
        """
        try:
            import openai
            
            openai.api_key = settings.OPENAI_API_KEY
            
            # Build conversation history
            recent_messages = conversation.messages.order_by('-created_at')[:5]
            messages = []
            
            # System prompt
            system_prompt = self._get_system_prompt(conversation.language, intent)
            messages.append({"role": "system", "content": system_prompt})
            
            # Add conversation history
            for msg in reversed(recent_messages):
                role = "user" if msg.sender_type == "user" else "assistant"
                messages.append({"role": role, "content": msg.message_text})
            
            # Generate response
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=messages,
                temperature=settings.AI_TEMPERATURE,
                max_tokens=settings.AI_MAX_TOKENS,
                timeout=settings.AI_RESPONSE_TIMEOUT,
            )
            
            return response.choices[0].message['content']
        
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    def _get_system_prompt(self, language, intent):
        """Get system prompt for GPT based on language and intent."""
        prompts = {
            'en': f"You are a helpful medical assistant for a hospital system. "
                  f"Current context: User wants to {intent}. "
                  f"Be professional, empathetic, and provide clear guidance.",
            
            'am': f"አንተ ለሆስፒታል ስርዓት ጠቃሚ የህክምና ረዳት ነህ። "
                  f"የአሁኑ አውድ፡ ተጠቃሚው {intent} ማድረግ ይፈልጋል። "
                  f"ሙያዊ፣ አሳቢ እና ግልጽ መመሪያ ስጥ።",
            
            'om': f"Ati gargaaraa fayyaa gaarii kan sirna hospitaalaa ti. "
                  f"Haala ammaa: Fayyadamaan {intent} gochuu barbaada. "
                  f"Ogeessa ta'ii, namaaf yaaduu fi qajeelfama ifaa kenni.",
        }
        
        return prompts.get(language, prompts['en'])
    
    def _get_welcome_message(self, language):
        """Get welcome message in specified language."""
        messages = {
            'en': "Hello! I'm your medical assistant. How can I help you today? "
                  "I can help you book appointments, check lab results, refill prescriptions, and answer health questions.",
            
            'am': "ሰላም! እኔ የጤና ረዳትዎ ነኝ። ዛሬ እንዴት ልርዳዎት እችላለሁ? "
                  "ቀጠሮዎችን መያዝ፣ የምርመራ ውጤቶችን መመልከት፣ መድሃኒት መሙላት እና የጤና ጥያቄዎችን መመለስ እችላለሁ።",
            
            'om': "Nagaa! Ani gargaaraa fayyaa keessan. Har'a akkamiin sin gargaaruu danda'a? "
                  "Beellama fudhachuu, bu'aa qorannoo ilaaluu, qoricha guutuu fi gaaffilee fayyaa deebisuu nan danda'a.",
            
            'ti': "ሰላም! ኣነ ሓኪም ሓጋዚኻ እየ። ሎሚ ከመይ ክሕግዘካ ይኽእል? "
                  "ቆጸራ ምሓዝ፣ ውጽኢት መርመራ ምርኣይ፣ መድሃኒት ምምላእን ሕቶታት ጥዕና ምምላስን ይኽእል።",
            
            'ar': "مرحبا! أنا مساعدك الطبي. كيف يمكنني مساعدتك اليوم؟ "
                  "يمكنني مساعدتك في حجز المواعيد، والتحقق من نتائج المختبر، وتجديد الوصفات الطبية، والإجابة على الأسئلة الصحية.",
            
            'so': "Nabadgelyo! Waxaan ahay caawiyaha caafimaad. Sidee kugu caawin karaa maanta? "
                  "Waxaan ku caawin karaa ballan qabasho, natiijada baarista eegid, dawooyinka buuxin iyo su'aalaha caafimaadka ka jawaabid.",
        }
        
        return messages.get(language, messages['en'])
    
    def _get_fallback_responses(self, intent, language):
        """Get fallback responses for each intent."""
        responses = {
            'book_appointment': {
                'en': "I can help you book an appointment. What type of appointment do you need? (General checkup, Specialist consultation, etc.)",
                'am': "ቀጠሮ ለመያዝ ልርዳዎት እችላለሁ። ምን ዓይነት ቀጠሮ ይፈልጋሉ? (አጠቃላይ ምርመራ፣ ስፔሻሊስት ምክክር ወዘተ)",
                'om': "Beellama fudhachuuf sin gargaaruu nan danda'a. Beellama gosa kamii barbaadda? (Qorannoo waliigalaa, mari'annoo ogeessaa, kkf)",
            },
            'check_appointment': {
                'en': "Let me check your upcoming appointments. Please wait a moment...",
                'am': "የሚመጡ ቀጠሮዎን እመለከታለሁ። እባክዎ ትንሽ ይጠብቁ...",
                'om': "Beellama kee isa dhufuu jiru haa ilaalu. Maaloo xiqqoo eegi...",
            },
            'lab_results': {
                'en': "I can help you view your lab results. Would you like to see your most recent results?",
                'am': "የምርመራ ውጤቶችዎን ለማየት ልርዳዎት እችላለሁ። የቅርብ ጊዜ ውጤቶችዎን ማየት ይፈልጋሉ?",
                'om': "Bu'aa qorannoo kee ilaaluu si gargaaruu nan danda'a. Bu'aa yeroo dhiyoo kee arguu barbaaddaa?",
            },
            'emergency': {
                'en': "⚠️ This seems like an emergency. Please call 911 or go to the nearest emergency room immediately if you're experiencing a medical emergency.",
                'am': "⚠️ ይህ አደጋ ያለበት ይመስላል። የጤና አደጋ እያጋጠመዎት ከሆነ እባክዎ 911 ይደውሉ ወይም ወዲያውኑ ወደ ቅርብ የአደጋ ጊዜ ክፍል ይሂዱ።",
                'om': "⚠️ Kun akka balaa ta'ee mul'ata. Yoo rakkoo fayyaa qabatte maaloo 911 bilbili yookaan battaluma kutaa balaa dhiyoo jiru dhaqi.",
            },
            'general_inquiry': {
                'en': "I'm here to help! You can ask me about appointments, lab results, prescriptions, or health questions.",
                'am': "እዚህ ለመርዳት ነኝ! ስለ ቀጠሮዎች፣ የምርመራ ውጤቶች፣ የመድሃኒት ማዘዣዎች ወይም የጤና ጥያቄዎች መጠየቅ ይችላሉ።",
                'om': "Kun gargaaruu nan danda'a! Waa'ee beellama, bu'aa qorannoo, daawaa yookaan gaaffilee fayyaa na gaafachuu dandeessa.",
            },
        }
        
        return responses.get(intent, responses['general_inquiry'])
    
    def end_conversation(self, conversation):
        """End a conversation."""
        conversation.end_conversation()
        logger.info(f"Ended conversation {conversation.id}")


# Singleton instance
_chatbot_service = None

def get_chatbot_service():
    """Get singleton chatbot service instance."""
    global _chatbot_service
    if _chatbot_service is None:
        _chatbot_service = ChatbotService()
    return _chatbot_service
