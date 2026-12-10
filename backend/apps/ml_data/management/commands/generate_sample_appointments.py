"""
Generate sample appointment data for ML testing.

This creates realistic appointment data with varying no-show patterns
for testing the ML pipeline.

Usage:
    python manage.py generate_sample_appointments --count 1000
"""
import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.organizations.models import Organization, Facility
from apps.patients.models import PatientProfile
from apps.appointments.models import (
    AppointmentType, ProviderAvailability, Appointment
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Generate sample appointment data for ML testing'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=1000,
            help='Number of appointments to generate',
        )
        parser.add_argument(
            '--days-back',
            type=int,
            default=365,
            help='How many days back to generate appointments',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=== Generating Sample Appointments ===\n'))
        
        count = options['count']
        days_back = options['days_back']
        
        # Get or create organization and facility
        org, _ = Organization.objects.get_or_create(
            name='Sample Hospital',
            defaults={
                'code': 'SAMPLE001',
                'email': 'info@samplehospital.com',
                'region': 'Addis Ababa',
                'country': 'Ethiopia',
            }
        )
        
        # Get or create facility type
        from apps.organizations.models import FacilityType
        facility_type, _ = FacilityType.objects.get_or_create(
            code='HOSPITAL',
            defaults={
                'name': 'Hospital',
                'description': 'General Hospital',
            }
        )
        
        facility, _ = Facility.objects.get_or_create(
            name='Main Campus',
            organization=org,
            defaults={
                'code': 'MAIN001',
                'facility_type': facility_type,
                'region': 'Addis Ababa',
                'city': 'Addis Ababa',
            }
        )
        
        self.stdout.write(f"Using facility: {facility.name}")
        
        # Create appointment types
        self.stdout.write("\nCreating appointment types...")
        apt_types = []
        for name, duration, priority in [
            ('General Checkup', 30, 50),
            ('Follow-up Visit', 20, 40),
            ('Specialist Consultation', 45, 70),
            ('Lab Results Review', 15, 30),
            ('Vaccination', 10, 60),
        ]:
            apt_type, _ = AppointmentType.objects.get_or_create(
                code=name.upper().replace(' ', '_'),
                defaults={
                    'name': name,
                    'default_duration_minutes': duration,
                    'priority_score': priority,
                }
            )
            apt_types.append(apt_type)
        
        self.stdout.write(f"Created {len(apt_types)} appointment types")
        
        # Create providers
        self.stdout.write("\nCreating providers...")
        providers = []
        for i in range(5):
            user, created = User.objects.get_or_create(
                email=f'doctor{i}@sample.com',
                defaults={
                    'username': f'doctor{i}',
                    'first_name': f'Doctor',
                    'last_name': f'Smith{i}',
                    'phone': f'+251911{i:06d}',
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            providers.append(user)
        
        self.stdout.write(f"Created {len(providers)} providers")
        
        # Create provider availability (Mon-Fri, 9-5)
        for provider in providers:
            for day in range(5):  # Monday to Friday
                ProviderAvailability.objects.get_or_create(
                    provider=provider,
                    facility=facility,
                    day_of_week=day,
                    defaults={
                        'start_time': '09:00',
                        'end_time': '17:00',
                        'effective_from': timezone.now().date() - timedelta(days=days_back),
                        'max_appointments_per_slot': 1,
                        'typical_no_show_rate': random.uniform(0.05, 0.25),
                        'average_running_late_minutes': random.randint(0, 15),
                    }
                )
        
        # Create patients with varying characteristics
        self.stdout.write("\nCreating patients...")
        patients = []
        num_patients = min(count // 2, 200)  # Create up to 200 patients
        
        for i in range(num_patients):
            user, created = User.objects.get_or_create(
                email=f'patient{i}@sample.com',
                defaults={
                    'username': f'patient{i}',
                    'first_name': f'Patient',
                    'last_name': f'Test{i}',
                    'phone': f'+251922{i:06d}',
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            
            # Create patient profile
            age = random.randint(18, 85)
            birth_date = timezone.now().date() - timedelta(days=age * 365)
            
            patient, _ = PatientProfile.objects.get_or_create(
                user=user,
                facility=facility,
                defaults={
                    'date_of_birth': birth_date,
                    'gender': random.choice(['male', 'female']),
                    'blood_type': random.choice(['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']),
                    'medical_record_number': f'MRN{i:06d}',
                    'phone_primary': f'+251922{i:06d}',
                }
            )
            patients.append(patient)
        
        self.stdout.write(f"Created {len(patients)} patients")
        
        # Generate appointments with realistic patterns
        self.stdout.write(f"\nGenerating {count} appointments...")
        
        # Patient archetypes with different no-show probabilities
        reliable_patients = patients[:len(patients)//3]  # 33% - rarely miss
        average_patients = patients[len(patients)//3:2*len(patients)//3]  # 33% - sometimes miss
        unreliable_patients = patients[2*len(patients)//3:]  # 33% - often miss
        
        appointments_created = 0
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days_back)
        
        for _ in range(count):
            # Random date in range
            days_offset = random.randint(0, days_back)
            apt_date = start_date + timedelta(days=days_offset)
            
            # Skip weekends
            if apt_date.weekday() >= 5:
                continue
            
            # Select patient (with preference for some to have multiple appointments)
            if random.random() < 0.3:  # 30% chance of repeat patient
                patient = random.choice(patients)
            else:
                # Choose based on archetype
                archetype_choice = random.random()
                if archetype_choice < 0.4:
                    patient = random.choice(reliable_patients)
                elif archetype_choice < 0.75:
                    patient = random.choice(average_patients)
                else:
                    patient = random.choice(unreliable_patients)
            
            # Random time (9 AM to 4 PM)
            hour = random.randint(9, 16)
            minute = random.choice([0, 15, 30, 45])
            start_time = f"{hour:02d}:{minute:02d}"
            
            # Select appointment type and provider
            apt_type = random.choice(apt_types)
            provider = random.choice(providers)
            
            # Calculate end time
            start_dt = datetime.strptime(start_time, "%H:%M")
            end_dt = start_dt + timedelta(minutes=apt_type.default_duration_minutes)
            end_time = end_dt.strftime("%H:%M")
            
            # Lead time (days between creation and appointment)
            if random.random() < 0.3:  # 30% short notice (1-3 days)
                lead_days = random.randint(1, 3)
            elif random.random() < 0.6:  # 60% normal (4-14 days)
                lead_days = random.randint(4, 14)
            else:  # 10% long advance (15-60 days)
                lead_days = random.randint(15, 60)
            
            created_date = apt_date - timedelta(days=lead_days)
            created_datetime = timezone.make_aware(
                datetime.combine(created_date, datetime.min.time())
            )
            
            # Determine if appointment is in the past
            is_past = apt_date < timezone.now().date()
            
            # Determine status based on patient archetype and patterns
            if is_past:
                # For past appointments, determine actual outcome
                base_no_show_prob = 0.15  # 15% base no-show rate
                
                # Adjust based on patient archetype
                if patient in reliable_patients:
                    no_show_prob = base_no_show_prob * 0.3  # ~5%
                elif patient in average_patients:
                    no_show_prob = base_no_show_prob  # ~15%
                else:
                    no_show_prob = base_no_show_prob * 2.5  # ~38%
                
                # Adjust based on lead time (short notice = higher no-show)
                if lead_days <= 3:
                    no_show_prob *= 1.5
                elif lead_days >= 30:
                    no_show_prob *= 1.2
                
                # Adjust based on time of day
                if hour <= 10:  # Early morning
                    no_show_prob *= 1.3
                elif hour >= 15:  # Late afternoon
                    no_show_prob *= 1.1
                
                # Adjust based on day of week
                if apt_date.weekday() == 0:  # Monday
                    no_show_prob *= 1.2
                elif apt_date.weekday() == 4:  # Friday
                    no_show_prob *= 1.15
                
                # Determine outcome
                rand_val = random.random()
                if rand_val < no_show_prob:
                    status = 'no_show'
                elif rand_val < no_show_prob + 0.05:  # 5% cancellation
                    status = 'cancelled'
                else:
                    status = 'completed'
            else:
                # Future appointments
                status = 'scheduled'
            
            # Reminder and confirmation (90% get reminders, 70% confirm)
            reminder_sent = random.random() < 0.9
            confirmed = random.random() < 0.7 if reminder_sent else random.random() < 0.3
            
            # Create appointment
            appointment = Appointment.objects.create(
                patient=patient,
                provider=provider,
                appointment_type=apt_type,
                facility=facility,
                appointment_date=apt_date,
                start_time=start_time,
                end_time=end_time,
                status=status,
                chief_complaint=random.choice([
                    'Routine checkup',
                    'Follow-up',
                    'Persistent cough',
                    'Headaches',
                    'Back pain',
                    'Stomach issues',
                    'Fatigue',
                ]),
                reminder_sent_at=created_datetime + timedelta(days=lead_days-2) if reminder_sent else None,
                confirmed_at=created_datetime + timedelta(days=lead_days-1) if confirmed else None,
                confirmed_by='sms' if confirmed else '',
                created_at=created_datetime,
                updated_at=created_datetime,
            )
            
            appointments_created += 1
            
            if appointments_created % 100 == 0:
                self.stdout.write(f"  Created {appointments_created} appointments...")
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully created {appointments_created} appointments!'))
        
        # Show summary statistics
        total = Appointment.objects.count()
        completed = Appointment.objects.filter(status='completed').count()
        no_shows = Appointment.objects.filter(status='no_show').count()
        cancelled = Appointment.objects.filter(status='cancelled').count()
        scheduled = Appointment.objects.filter(status='scheduled').count()
        
        self.stdout.write('\n=== Summary Statistics ===')
        self.stdout.write(f"Total appointments: {total}")
        self.stdout.write(f"Completed: {completed} ({completed/total*100:.1f}%)")
        self.stdout.write(f"No-shows: {no_shows} ({no_shows/total*100:.1f}%)")
        self.stdout.write(f"Cancelled: {cancelled} ({cancelled/total*100:.1f}%)")
        self.stdout.write(f"Scheduled: {scheduled} ({scheduled/total*100:.1f}%)")
        
        self.stdout.write('\n=== Next Steps ===')
        self.stdout.write('1. Export data:')
        self.stdout.write(f'   py manage.py export_appointment_data --days {days_back} --output data/appointments.csv')
        self.stdout.write('\n2. Train model:')
        self.stdout.write('   py manage.py train_noshow_model --data data/appointments.csv')
