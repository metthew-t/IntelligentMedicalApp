"""
Appointment data collector for ML training.

Collects and prepares appointment data for no-show prediction model training.
"""
import pandas as pd
from datetime import datetime, timedelta
from django.db.models import Count, Avg, Q, F
from django.utils import timezone
from apps.appointments.models import Appointment, AppointmentType
from apps.patients.models import PatientProfile


class AppointmentDataCollector:
    """
    Collects appointment data with features for ML training.
    """
    
    def __init__(self, start_date=None, end_date=None):
        """
        Initialize collector with date range.
        
        Args:
            start_date: Start date for data collection
            end_date: End date for data collection
        """
        self.start_date = start_date or (timezone.now() - timedelta(days=365)).date()
        self.end_date = end_date or timezone.now().date()
    
    def collect_appointment_features(self):
        """
        Collect appointment data with engineered features.
        
        Returns:
            DataFrame with appointment features
        """
        # Get completed or no-show appointments in date range
        appointments = Appointment.objects.filter(
            appointment_date__gte=self.start_date,
            appointment_date__lte=self.end_date,
            status__in=['completed', 'no_show', 'cancelled']
        ).select_related(
            'patient', 'patient__user', 'provider', 'appointment_type', 'facility'
        )
        
        data = []
        
        for apt in appointments:
            # Calculate patient historical metrics
            patient_history = self._get_patient_history(apt.patient, apt.appointment_date)
            
            # Build feature dict
            features = {
                # Appointment ID
                'appointment_id': str(apt.id),
                
                # Date/Time Features
                'appointment_date': apt.appointment_date,
                'day_of_week': apt.appointment_date.weekday(),  # 0=Monday, 6=Sunday
                'day_of_month': apt.appointment_date.day,
                'month': apt.appointment_date.month,
                'is_weekend': 1 if apt.appointment_date.weekday() >= 5 else 0,
                'hour_of_day': apt.start_time.hour,
                'is_morning': 1 if apt.start_time.hour < 12 else 0,
                'is_afternoon': 1 if 12 <= apt.start_time.hour < 17 else 0,
                'is_evening': 1 if apt.start_time.hour >= 17 else 0,
                
                # Lead Time (days between creation and appointment)
                'lead_time_days': (apt.appointment_date - apt.created_at.date()).days if apt.created_at else 0,
                
                # Appointment Type Features
                'appointment_duration_minutes': apt.appointment_type.default_duration_minutes,
                'appointment_priority_score': apt.appointment_type.priority_score,
                'requires_preparation': 1 if apt.appointment_type.requires_preparation else 0,
                
                # Patient Demographics
                'patient_age': self._calculate_age(apt.patient.date_of_birth, apt.appointment_date),
                'patient_gender': 1 if apt.patient.gender == 'male' else 0,  # 1=male, 0=female
                
                # Patient History Metrics
                'total_past_appointments': patient_history['total_appointments'],
                'past_completed': patient_history['completed_count'],
                'past_no_shows': patient_history['no_show_count'],
                'past_cancellations': patient_history['cancelled_count'],
                'past_no_show_rate': patient_history['no_show_rate'],
                'past_cancellation_rate': patient_history['cancellation_rate'],
                'days_since_last_appointment': patient_history['days_since_last'],
                'is_new_patient': 1 if patient_history['total_appointments'] == 0 else 0,
                
                # Provider Features
                'provider_id': str(apt.provider.id),
                'provider_avg_running_late': self._get_provider_avg_late(apt.provider),
                
                # Reminder/Confirmation Features
                'reminder_sent': 1 if apt.reminder_sent_at else 0,
                'confirmation_requested': 1 if apt.confirmation_requested_at else 0,
                'confirmed': 1 if apt.confirmed_at else 0,
                'days_between_reminder_and_appointment': self._days_between(
                    apt.reminder_sent_at, apt.appointment_date
                ) if apt.reminder_sent_at else None,
                
                # AI Prediction (if available)
                'predicted_no_show_risk': apt.no_show_risk_score,
                
                # TARGET VARIABLE
                'actual_outcome': 'no_show' if apt.status == 'no_show' else (
                    'cancelled' if apt.status == 'cancelled' else 'completed'
                ),
                'no_show': 1 if apt.status == 'no_show' else 0,  # Binary target
                'cancelled': 1 if apt.status == 'cancelled' else 0,
                'completed': 1 if apt.status == 'completed' else 0,
            }
            
            data.append(features)
        
        # Convert to DataFrame
        df = pd.DataFrame(data)
        
        return df
    
    def _get_patient_history(self, patient, before_date):
        """
        Get patient's appointment history before a specific date.
        
        Args:
            patient: PatientProfile instance
            before_date: Date to calculate history before
        
        Returns:
            Dict with historical metrics
        """
        # Get all appointments before this date
        past_appointments = Appointment.objects.filter(
            patient=patient,
            appointment_date__lt=before_date,
            status__in=['completed', 'no_show', 'cancelled']
        )
        
        total = past_appointments.count()
        
        if total == 0:
            return {
                'total_appointments': 0,
                'completed_count': 0,
                'no_show_count': 0,
                'cancelled_count': 0,
                'no_show_rate': 0.0,
                'cancellation_rate': 0.0,
                'days_since_last': None,
            }
        
        completed = past_appointments.filter(status='completed').count()
        no_shows = past_appointments.filter(status='no_show').count()
        cancelled = past_appointments.filter(status='cancelled').count()
        
        # Get most recent appointment
        last_apt = past_appointments.order_by('-appointment_date').first()
        days_since_last = (before_date - last_apt.appointment_date).days if last_apt else None
        
        return {
            'total_appointments': total,
            'completed_count': completed,
            'no_show_count': no_shows,
            'cancelled_count': cancelled,
            'no_show_rate': no_shows / total if total > 0 else 0.0,
            'cancellation_rate': cancelled / total if total > 0 else 0.0,
            'days_since_last': days_since_last,
        }
    
    def _calculate_age(self, birth_date, reference_date):
        """Calculate age in years at reference date."""
        if not birth_date:
            return None
        
        age = reference_date.year - birth_date.year
        if reference_date.month < birth_date.month or (
            reference_date.month == birth_date.month and reference_date.day < birth_date.day
        ):
            age -= 1
        
        return age
    
    def _get_provider_avg_late(self, provider):
        """Get provider's average running late time."""
        # Get provider availability records
        from apps.appointments.models import ProviderAvailability
        
        avg_late = ProviderAvailability.objects.filter(
            provider=provider,
            is_active=True
        ).aggregate(avg=Avg('average_running_late_minutes'))['avg']
        
        return avg_late or 0
    
    def _days_between(self, datetime_obj, date_obj):
        """Calculate days between datetime and date."""
        if not datetime_obj or not date_obj:
            return None
        
        return (date_obj - datetime_obj.date()).days
    
    def export_to_csv(self, file_path):
        """
        Export collected data to CSV file.
        
        Args:
            file_path: Path to save CSV file
        
        Returns:
            Number of records exported
        """
        df = self.collect_appointment_features()
        df.to_csv(file_path, index=False)
        return len(df)
    
    def get_summary_statistics(self):
        """
        Get summary statistics of collected data.
        
        Returns:
            Dict with summary stats
        """
        df = self.collect_appointment_features()
        
        if len(df) == 0:
            return {
                'total_records': 0,
                'date_range': f"{self.start_date} to {self.end_date}",
            }
        
        return {
            'total_records': len(df),
            'date_range': f"{self.start_date} to {self.end_date}",
            'no_show_count': df['no_show'].sum(),
            'no_show_rate': df['no_show'].mean() * 100,
            'cancellation_count': df['cancelled'].sum(),
            'cancellation_rate': df['cancelled'].mean() * 100,
            'completion_count': df['completed'].sum(),
            'completion_rate': df['completed'].mean() * 100,
            'new_patients': df['is_new_patient'].sum(),
            'avg_lead_time_days': df['lead_time_days'].mean(),
            'weekend_appointments': df['is_weekend'].sum(),
        }
