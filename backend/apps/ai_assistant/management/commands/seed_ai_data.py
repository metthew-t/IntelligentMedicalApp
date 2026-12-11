"""Management command to seed AI assistant data."""

from django.core.management.base import BaseCommand
from apps.ai_assistant.models import ChatbotIntent, MedicalKnowledgeEntry
from apps.notifications.models import NotificationTemplate
from apps.ai_assistant.models import NotificationTemplateTranslation


class Command(BaseCommand):
    """Seed chatbot intents and medical knowledge."""
    
    help = 'Seed AI assistant with intents, knowledge, and translations'
    
    def handle(self, *args, **options):
        """Execute command."""
        self.stdout.write('Seeding AI assistant data...')
        
        # Seed chatbot intents
        self.seed_intents()
        
        # Seed medical knowledge
        self.seed_knowledge()
        
        # Seed notification translations
        self.seed_translations()
        
        self.stdout.write(self.style.SUCCESS('✓ AI assistant data seeded successfully'))
    
    def seed_intents(self):
        """Seed chatbot intents."""
        self.stdout.write('  Seeding chatbot intents...')
        
        intents = [
            {
                'name': 'greeting',
                'display_name': 'Greeting',
                'description': 'User greets the bot',
                'category': 'general',
                'training_phrases': {
                    'en': ['hello', 'hi', 'hey', 'good morning', 'good afternoon'],
                    'am': ['ሰላም', 'ጤና ይስጥልኝ'],
                    'om': ['akkam', 'akkam jirtu'],
                    'ti': ['ሰላም'],
                    'ar': ['مرحبا', 'السلام عليكم'],
                    'so': ['nabad', 'is ka warran']
                },
                'response_templates': {
                    'en': ['Hello! How can I help you today?', 'Hi there! What can I do for you?'],
                    'am': ['ሰላም! ዛሬ እንዴት ልርዳዎት እችላለሁ?', 'ጤና ይስጥልኝ! ምን ማድረግ እችላለሁ?'],
                    'om': ['Akkam! Har\'a maal si gargaaruu danda\'a?', 'Akkam jirtu! Maal isin barbaadu?'],
                    'ar': ['مرحبا! كيف يمكنني مساعدتك اليوم؟', 'أهلا! ماذا يمكنني أن أفعل لك؟'],
                    'ti': ['ሰላም! ሎሚ ከመይ ክሕግዘካ እኽእል?'],
                    'so': ['Nabad! Maanta sidee ku caawin karaa?']
                },
                'action_type': 'text_response',
                'priority': 100
            },
            {
                'name': 'book_appointment',
                'display_name': 'Book Appointment',
                'description': 'User wants to book an appointment',
                'category': 'appointment',
                'training_phrases': {
                    'en': ['book appointment', 'schedule appointment', 'make appointment', 'see doctor', 'doctor visit'],
                    'am': ['ቀጠሮ', 'ሐኪም ማየት'],
                    'om': ['beela', 'ogeessa arguu'],
                    'ti': ['ቆጸራ'],
                    'ar': ['موعد', 'حجز موعد'],
                    'so': ['ballan', 'dhakhtar arki']
                },
                'response_templates': {
                    'en': ['I can help you book an appointment. Which doctor would you like to see?'],
                    'am': ['ቀጠሮ ለማስያዝ ልርዳዎት እችላለሁ። የትኛውን ሐኪም ማየት ይፈልጋሉ?'],
                    'om': ['Beela si gargaaruuf nan danda\'a. Ogeessa eenyuu arguu barbaaddaa?'],
                    'ar': ['يمكنني مساعدتك في حجز موعد. أي طبيب تريد أن تراه؟'],
                    'ti': ['ቆጸራ ንምርካብ ክሕግዘካ እኽእል። ኣየናይ ሓኪም ክትርእይ ትደሊ?'],
                    'so': ['Waxaan ku caawin karaa inaad ballan qabsato. Dhakhtarka ee ku aragti doonto?']
                },
                'required_parameters': ['doctor_specialty', 'preferred_date'],
                'action_type': 'redirect',
                'priority': 90
            },
            {
                'name': 'check_appointment',
                'display_name': 'Check Appointment',
                'description': 'User wants to check existing appointment',
                'category': 'appointment',
                'training_phrases': {
                    'en': ['my appointment', 'check appointment', 'appointment status', 'when is my appointment'],
                    'am': ['የኔ ቀጠሮ', 'ቀጠሮዬን መመልከት'],
                    'om': ['beela koo', 'beela koo ilaali'],
                    'ar': ['موعدي', 'تحقق من الموعد'],
                    'so': ['ballankaaga', 'ballan hubinta']
                },
                'response_templates': {
                    'en': ['Let me check your appointments.'],
                    'am': ['ቀጠሮዎን ልፈትሽ።'],
                    'om': ['Beela keessan haa sakatta\'u.'],
                    'ar': ['دعني أتحقق من مواعيدك.'],
                    'ti': ['ቆጸራኻ ክፈትሽ።'],
                    'so': ['Aan hubinno ballankaaga.']
                },
                'action_type': 'api_call',
                'priority': 85
            },
            {
                'name': 'emergency',
                'display_name': 'Emergency',
                'description': 'Medical emergency',
                'category': 'emergency',
                'training_phrases': {
                    'en': ['emergency', 'urgent', 'help', 'critical', 'ambulance'],
                    'am': ['አደጋ', 'አደጋ ጊዜ', 'እርዳታ'],
                    'om': ['balaa', 'ammuma', 'gargaarsa'],
                    'ar': ['طوارئ', 'عاجل', 'مساعدة'],
                    'ti': ['ጊዜያዊ', 'ህጹጽ'],
                    'so': ['degdeg', 'caawimaad']
                },
                'response_templates': {
                    'en': ['This is an emergency line. Please call 911 or go to the nearest emergency room immediately!'],
                    'am': ['ይህ የአደጋ ጊዜ መስመር ነው። እባክዎ 911 ደውለው ወይም ወደ ቅርብዎ ያለው የአደጋ ጊዜ ክፍል ይሂዱ!'],
                    'om': ['Kun sarara balaa yommuuti. Mee 911 itti bilbilaa ykn gara kutaa balaa dhiyootti dafaa!'],
                    'ar': ['هذا خط طوارئ. يرجى الاتصال بـ 911 أو الذهاب إلى أقرب غرفة طوارئ على الفور!'],
                    'ti': ['እዚ ናይ ህጹጽ መስመር እዩ። በኻኻ 911 ደውል ወይ ናብ እቲ ቀረባ ህጹጽ ክፍሊ ሒዝ!'],
                    'so': ['Kani waa khadka degdegga ah. Fadlan wac 911 ama tag qolka degdegga ugu dhow markiiba!']
                },
                'action_type': 'escalate',
                'priority': 100
            },
            {
                'name': 'goodbye',
                'display_name': 'Goodbye',
                'description': 'User wants to end conversation',
                'category': 'general',
                'training_phrases': {
                    'en': ['bye', 'goodbye', 'thanks', 'thank you', 'exit', 'quit'],
                    'am': ['ቻው', 'እንግዲህ'],
                    'om': ['nagaatti', 'galatoomaa'],
                    'ar': ['وداعا', 'شكرا'],
                    'ti': ['ሰላም', 'የቐንየልና'],
                    'so': ['nabadgelyo', 'mahadsanid']
                },
                'response_templates': {
                    'en': ['Goodbye! Take care and feel better soon.', 'Thank you for using our service. Stay healthy!'],
                    'am': ['ቻው! እንከባከብ እና በቅርብ ጊዜ ይሻሉ።', 'አገልግሎታችንን ስለተጠቀሙ እናመሰግናለን። ጤናማ ይሁኑ!'],
                    'om': ['Nagaatti! Of eeggadhaa fi ariifachiisaa.'],
                    'ar': ['وداعا! اعتن بنفسك وتحسن قريبا.'],
                    'ti': ['ሰላም! ተጠንቀቕ እሞ ብቐሊሉ ጽቡቕ ኩን።'],
                    'so': ['Nabadgelyo! Isku xannaanee oo dhaqso bogsow.']
                },
                'action_type': 'text_response',
                'priority': 100
            }
        ]
        
        created_count = 0
        for intent_data in intents:
            intent, created = ChatbotIntent.objects.get_or_create(
                name=intent_data['name'],
                defaults=intent_data
            )
            if created:
                created_count += 1
        
        self.stdout.write(f'    Created {created_count} intents (total: {len(intents)})')
    
    def seed_knowledge(self):
        """Seed medical knowledge entries."""
        self.stdout.write('  Seeding medical knowledge...')
        
        knowledge_entries = [
            {
                'code': 'kb_visiting_hours',
                'category': 'general',
                'content': {
                    'en': {
                        'title': 'Hospital Visiting Hours',
                        'question': 'What are the hospital visiting hours?',
                        'answer': 'Our visiting hours are 10:00 AM to 8:00 PM daily. ICU visits are restricted to 15 minutes per hour.'
                    },
                    'am': {
                        'title': 'የሆስፒታል ጉብኝት ሰዓት',
                        'question': 'የሆስፒታል ጉብኝት ሰዓት ምን ያህል ነው?',
                        'answer': 'የእኛ የጉብኝት ሰዓት ከቀን 10:00 እስከ ማታ 8:00 ነው። ICU ጉብኝቶች በሰዓት ለ15 ደቂቃ የተገደቡ ናቸው።'
                    },
                    'om': {
                        'title': 'Sa\'aatii Daawwannaa Hospitaalaa',
                        'question': 'Sa\'aatiin daawwannaa hospitaalaa meeqa?',
                        'answer': 'Sa\'aatiin daawwannaa keenyaa guyyaa guyyaan sa\'aatii 10:00 hanga galgala 8:00 dha.'
                    }
                },
                'keywords': {
                    'en': ['visiting hours', 'visiting time', 'ICU'],
                    'am': ['የጉብኝት ሰዓት', 'ጉብኝት', 'ICU'],
                    'om': ['sa\'aatii daawwannaa', 'daawwannaa']
                }
            },
            {
                'code': 'kb_book_appointment',
                'category': 'general',
                'content': {
                    'en': {
                        'title': 'How to Book Appointment',
                        'question': 'How do I book an appointment?',
                        'answer': 'You can book an appointment by calling our hotline, using our mobile app, or visiting the hospital reception.'
                    },
                    'am': {
                        'title': 'ቀጠሮ እንዴት ማስያዝ እችላለሁ',
                        'question': 'ቀጠሮ እንዴት ማስያዝ እችላለሁ?',
                        'answer': 'በስልክ ቁጥራችን በመደወል፣ በሞባይል መተግበሪያችን በመጠቀም ወይም የሆስፒታል መቀበያ በመጎብኘት ቀጠሮ ማስያዝ ይችላሉ።'
                    }
                },
                'keywords': {
                    'en': ['book appointment', 'schedule', 'appointment'],
                    'am': ['ቀጠሮ', 'መርሃ ግብር', 'ቀጠሮ ማስያዝ']
                }
            },
            {
                'code': 'kb_emergency',
                'category': 'first_aid',
                'content': {
                    'en': {
                        'title': 'Medical Emergency',
                        'question': 'What should I do in a medical emergency?',
                        'answer': 'In a medical emergency, call 911 immediately or visit our emergency department which is open 24/7.'
                    },
                    'am': {
                        'title': 'የህክምና አደጋ',
                        'question': 'በህክምና አደጋ ጊዜ ምን ማድረግ አለብኝ?',
                        'answer': 'በህክምና አደጋ ጊዜ 911 በአስቸኳይ ደውለው ወይም 24/7 የተከፈተ የአደጋ ጊዜ ክፍላችንን ይጎብኙ።'
                    }
                },
                'keywords': {
                    'en': ['emergency', 'urgent care', '911'],
                    'am': ['አደጋ', 'አደጋ ጊዜ', '911']
                }
            }
        ]
        
        created_count = 0
        for entry_data in knowledge_entries:
            entry, created = MedicalKnowledgeEntry.objects.get_or_create(
                code=entry_data['code'],
                defaults=entry_data
            )
            if created:
                created_count += 1
        
        self.stdout.write(f'    Created {created_count} knowledge entries (total: {len(knowledge_entries)})')
    
    def seed_translations(self):
        """Seed notification template translations."""
        self.stdout.write('  Seeding notification translations...')
        
        # Get existing templates
        templates = NotificationTemplate.objects.all()
        
        if not templates.exists():
            self.stdout.write('    No notification templates found. Run seed_notifications first.')
            return
        
        created_count = 0
        
        # Appointment confirmation translations
        appt_confirm = templates.filter(name='appointment_confirmation').first()
        if appt_confirm:
            translations = [
                {
                    'language': 'am',
                    'subject': 'የቀጠሮ ማረጋገጫ',
                    'body_text': 'ውድ {{ patient_name }}, የእርስዎ ቀጠሮ ከ Dr. {{ doctor_name }} ጋር በ {{ appointment_date }} ተረጋግጧል።',
                    'body_html': '<p>ውድ {{ patient_name }},</p><p>የእርስዎ ቀጠሮ ከ <strong>Dr. {{ doctor_name }}</strong> ጋር በ {{ appointment_date }} ተረጋግጧል።</p>'
                },
                {
                    'language': 'om',
                    'subject': 'Mirkaneessa Beela',
                    'body_text': 'Jaallatamaa {{ patient_name }}, beelli keessan Dr. {{ doctor_name }} waliin {{ appointment_date }} irratti mirkaneeffameera.',
                    'body_html': '<p>Jaallatamaa {{ patient_name }},</p><p>Beelli keessan <strong>Dr. {{ doctor_name }}</strong> waliin {{ appointment_date }} irratti mirkaneeffameera.</p>'
                }
            ]
            
            for trans_data in translations:
                trans, created = NotificationTemplateTranslation.objects.get_or_create(
                    template=appt_confirm,
                    language=trans_data['language'],
                    defaults=trans_data
                )
                if created:
                    created_count += 1
        
        # Appointment reminder translations
        appt_reminder = templates.filter(name='appointment_reminder').first()
        if appt_reminder:
            translations = [
                {
                    'language': 'am',
                    'subject': 'የቀጠሮ ማሳሰቢያ',
                    'body_text': 'ውድ {{ patient_name }}, ይህ ቀጠሮዎን ማሳሰቢያ ነው ከ Dr. {{ doctor_name }} ጋር በ {{ appointment_date }}። እባክዎን 15 ደቂቃ ቀድመው ይምጡ።',
                    'body_html': '<p>ውድ {{ patient_name }},</p><p>ይህ ቀጠሮዎን ማሳሰቢያ ነው ከ <strong>Dr. {{ doctor_name }}</strong> ጋር በ {{ appointment_date }}። እባክዎን 15 ደቂቃ ቀድመው ይምጡ።</p>'
                },
                {
                    'language': 'om',
                    'subject': 'Yaadachiisa Beela',
                    'body_text': 'Jaallatamaa {{ patient_name }}, kun yaadachiisa beela keessanii Dr. {{ doctor_name }} waliin {{ appointment_date }} irratti. Mee daqiiqaa 15 dursitanii koottaa.',
                    'body_html': '<p>Jaallatamaa {{ patient_name }},</p><p>Kun yaadachiisa beela keessanii <strong>Dr. {{ doctor_name }}</strong> waliin {{ appointment_date }} irratti. Mee daqiiqaa 15 dursitanii koottaa.</p>'
                }
            ]
            
            for trans_data in translations:
                trans, created = NotificationTemplateTranslation.objects.get_or_create(
                    template=appt_reminder,
                    language=trans_data['language'],
                    defaults=trans_data
                )
                if created:
                    created_count += 1
        
        self.stdout.write(f'    Created {created_count} notification translations')
