"""
Seed default notification templates.
"""
from django.core.management.base import BaseCommand
from apps.notifications.models import NotificationTemplate


class Command(BaseCommand):
    help = 'Create default notification templates'
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=== Seeding Notification Templates ===\n'))
        
        templates = [
            {
                'code': 'appointment_reminder_24h',
                'name': 'Appointment Reminder - 24 Hours',
                'description': 'Reminder sent 24 hours before appointment',
                'subject': 'Appointment Reminder - Tomorrow',
                'body_text': 'Hi {{patient_name}}, this is a reminder about your appointment tomorrow at {{appointment_time}} with {{doctor_name}} at {{facility_name}}. Please arrive 15 minutes early. Reply CONFIRM to confirm or CANCEL to cancel.',
                'category': 'appointment',
                'priority': 'normal',
                'supports_sms': True,
                'supports_email': True,
                'supports_push': True,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'doctor_name': 'Provider full name',
                    'appointment_date': 'Appointment date',
                    'appointment_time': 'Appointment time',
                    'facility_name': 'Facility name',
                    'appointment_type': 'Type of appointment',
                }
            },
            {
                'code': 'appointment_reminder_2h',
                'name': 'Appointment Reminder - 2 Hours',
                'description': 'Reminder sent 2 hours before appointment',
                'subject': 'Appointment Today - 2 Hours',
                'body_text': 'Reminder: Your appointment with {{doctor_name}} is in 2 hours at {{appointment_time}}. Location: {{facility_name}}. See you soon!',
                'category': 'appointment',
                'priority': 'high',
                'supports_sms': True,
                'supports_email': False,
                'supports_push': True,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'doctor_name': 'Provider full name',
                    'appointment_time': 'Appointment time',
                    'facility_name': 'Facility name',
                }
            },
            {
                'code': 'appointment_reminder_30min',
                'name': 'Appointment Reminder - 30 Minutes',
                'description': 'Reminder sent 30 minutes before appointment',
                'subject': 'Your Appointment Starts Soon',
                'body_text': 'Your appointment with {{doctor_name}} starts in 30 minutes at {{facility_name}}. Please check in at the front desk.',
                'category': 'appointment',
                'priority': 'high',
                'supports_sms': False,
                'supports_email': False,
                'supports_push': True,
                'supports_in_app': True,
                'available_variables': {
                    'doctor_name': 'Provider full name',
                    'facility_name': 'Facility name',
                }
            },
            {
                'code': 'appointment_confirmed',
                'name': 'Appointment Confirmed',
                'description': 'Sent when appointment is confirmed',
                'subject': 'Appointment Confirmed',
                'body_text': 'Your appointment on {{appointment_date}} at {{appointment_time}} with {{doctor_name}} has been confirmed. Location: {{facility_name}}.',
                'category': 'appointment',
                'priority': 'normal',
                'supports_sms': True,
                'supports_email': True,
                'supports_push': True,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'doctor_name': 'Provider full name',
                    'appointment_date': 'Appointment date',
                    'appointment_time': 'Appointment time',
                    'facility_name': 'Facility name',
                }
            },
            {
                'code': 'appointment_cancelled',
                'name': 'Appointment Cancelled',
                'description': 'Sent when appointment is cancelled',
                'subject': 'Appointment Cancelled',
                'body_text': 'Your appointment on {{appointment_date}} at {{appointment_time}} with {{doctor_name}} has been cancelled. Please contact us to reschedule.',
                'category': 'appointment',
                'priority': 'high',
                'supports_sms': True,
                'supports_email': True,
                'supports_push': True,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'doctor_name': 'Provider full name',
                    'appointment_date': 'Appointment date',
                    'appointment_time': 'Appointment time',
                }
            },
            {
                'code': 'test_results_available',
                'name': 'Test Results Available',
                'description': 'Notification when test results are ready',
                'subject': 'Your Test Results Are Ready',
                'body_text': 'Hi {{patient_name}}, your {{test_type}} results are now available. Please log in to your patient portal to view them, or contact your provider.',
                'category': 'clinical',
                'priority': 'high',
                'supports_sms': True,
                'supports_email': True,
                'supports_push': True,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'test_type': 'Type of test',
                }
            },
            {
                'code': 'prescription_ready',
                'name': 'Prescription Ready for Pickup',
                'description': 'Notification when prescription is ready',
                'subject': 'Prescription Ready',
                'body_text': 'Your prescription for {{medication_name}} is ready for pickup at {{pharmacy_name}}. Prescription ID: {{prescription_id}}.',
                'category': 'clinical',
                'priority': 'normal',
                'supports_sms': True,
                'supports_email': True,
                'supports_push': True,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'medication_name': 'Medication name',
                    'pharmacy_name': 'Pharmacy name',
                    'prescription_id': 'Prescription ID',
                }
            },
            {
                'code': 'billing_statement',
                'name': 'Billing Statement Available',
                'description': 'Notification when billing statement is ready',
                'subject': 'New Billing Statement',
                'body_text': 'Your billing statement for {{service_date}} is now available. Amount due: {{amount}} ETB. View details in your portal.',
                'category': 'billing',
                'priority': 'normal',
                'supports_sms': False,
                'supports_email': True,
                'supports_push': False,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'service_date': 'Date of service',
                    'amount': 'Amount due',
                }
            },
            {
                'code': 'emergency_alert',
                'name': 'Emergency Alert',
                'description': 'Critical emergency notification',
                'subject': 'URGENT: Emergency Alert',
                'body_text': 'URGENT: {{alert_message}}. Please contact us immediately or go to the nearest emergency room.',
                'category': 'emergency',
                'priority': 'urgent',
                'supports_sms': True,
                'supports_email': True,
                'supports_push': True,
                'supports_in_app': True,
                'supports_whatsapp': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'alert_message': 'Emergency message',
                }
            },
            {
                'code': 'welcome_patient',
                'name': 'Welcome New Patient',
                'description': 'Welcome message for new patients',
                'subject': 'Welcome to {{facility_name}}',
                'body_text': 'Welcome to {{facility_name}}, {{patient_name}}! Your patient portal is now active. You can schedule appointments, view records, and message your care team. Download our mobile app to get started.',
                'category': 'administrative',
                'priority': 'normal',
                'supports_sms': False,
                'supports_email': True,
                'supports_push': False,
                'supports_in_app': True,
                'available_variables': {
                    'patient_name': 'Patient full name',
                    'facility_name': 'Facility name',
                }
            },
        ]
        
        created_count = 0
        updated_count = 0
        
        for template_data in templates:
            template, created = NotificationTemplate.objects.update_or_create(
                code=template_data['code'],
                defaults=template_data
            )
            
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created: {template.name}'))
            else:
                updated_count += 1
                self.stdout.write(f'  → Updated: {template.name}')
        
        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Seeding complete! Created {created_count}, Updated {updated_count}'
        ))
