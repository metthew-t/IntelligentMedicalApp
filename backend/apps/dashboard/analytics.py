"""
Dashboard analytics service.

Computes real-time metrics and KPIs for the executive dashboard.
"""
from datetime import datetime, timedelta
from django.db.models import Count, Q, Avg, Sum, F, ExpressionWrapper, fields
from django.utils import timezone
from django.db.models.functions import TruncDate, TruncHour, ExtractHour, ExtractWeekDay

from apps.appointments.models import Appointment
from apps.patients.models import PatientProfile
from apps.ml_data.models import MLModel, MLPrediction


class DashboardAnalytics:
    """
    Main analytics service for executive dashboard.
    Provides methods to compute various metrics and KPIs.
    """
    
    def __init__(self, facility=None, start_date=None, end_date=None):
        """
        Initialize analytics service.
        
        Args:
            facility: Facility to filter by (None for all)
            start_date: Start date for metrics (default: today)
            end_date: End date for metrics (default: today)
        """
        self.facility = facility
        self.start_date = start_date or timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        self.end_date = end_date or timezone.now().replace(hour=23, minute=59, second=59, microsecond=999999)
    
    def get_appointment_kpis(self):
        """
        Get key appointment metrics.
        
        Returns:
            dict: Appointment KPIs including total, no-show rate, etc.
        """
        # Base queryset - filter by date
        qs = Appointment.objects.filter(
            appointment_date__gte=self.start_date.date(),
            appointment_date__lte=self.end_date.date(),
        )
        
        if self.facility:
            qs = qs.filter(facility=self.facility)
        
        # Count by status
        status_counts = qs.values('status').annotate(count=Count('id'))
        status_dict = {item['status']: item['count'] for item in status_counts}
        
        total = qs.count()
        completed = status_dict.get('completed', 0)
        no_show = status_dict.get('no_show', 0)
        cancelled = status_dict.get('cancelled', 0)
        scheduled = status_dict.get('scheduled', 0)
        
        # Calculate rates
        no_show_rate = (no_show / total * 100) if total > 0 else 0
        cancellation_rate = (cancelled / total * 100) if total > 0 else 0
        completion_rate = (completed / total * 100) if total > 0 else 0
        
        # Average lead time is not tracked in booked_at field
        # We'll calculate this if needed later
        avg_lead_time_days = None
        
        return {
            'total_appointments': total,
            'completed': completed,
            'no_show': no_show,
            'cancelled': cancelled,
            'scheduled': scheduled,
            'no_show_rate': round(no_show_rate, 2),
            'cancellation_rate': round(cancellation_rate, 2),
            'completion_rate': round(completion_rate, 2),
            'avg_lead_time_days': round(avg_lead_time_days, 1) if avg_lead_time_days else None,
        }
    
    def get_appointment_trends(self, group_by='day', days=30):
        """
        Get appointment trends over time.
        
        Args:
            group_by: 'day' or 'hour'
            days: Number of days to look back
        
        Returns:
            list: Time series data
        """
        start = timezone.now().date() - timedelta(days=days)
        
        qs = Appointment.objects.filter(
            appointment_date__gte=start,
            appointment_date__lte=timezone.now().date(),
        )
        
        if self.facility:
            qs = qs.filter(facility=self.facility)
        
        if group_by == 'day':
            # Group by day
            trends = qs.values('appointment_date').annotate(
                total=Count('id'),
                completed=Count('id', filter=Q(status='completed')),
                no_show=Count('id', filter=Q(status='no_show')),
                cancelled=Count('id', filter=Q(status='cancelled')),
            ).order_by('appointment_date')
            
            return [
                {
                    'date': item['appointment_date'].isoformat(),
                    'total': item['total'],
                    'completed': item['completed'],
                    'no_show': item['no_show'],
                    'cancelled': item['cancelled'],
                    'no_show_rate': round(item['no_show'] / item['total'] * 100, 2) if item['total'] > 0 else 0,
                }
                for item in trends
            ]
        
        else:  # group_by == 'hour'
            # Group by hour for today
            today = timezone.now().date()
            
            trends = qs.filter(
                appointment_date=today
            ).annotate(
                hour=ExtractHour('start_time')
            ).values('hour').annotate(
                total=Count('id'),
                completed=Count('id', filter=Q(status='completed')),
                no_show=Count('id', filter=Q(status='no_show')),
            ).order_by('hour')
            
            return [
                {
                    'hour': item['hour'],
                    'total': item['total'],
                    'completed': item['completed'],
                    'no_show': item['no_show'],
                    'no_show_rate': round(item['no_show'] / item['total'] * 100, 2) if item['total'] > 0 else 0,
                }
                for item in trends
            ]
    
    def get_no_show_by_time(self):
        """
        Get no-show rates by time of day and day of week.
        
        Returns:
            dict: No-show patterns by time
        """
        qs = Appointment.objects.filter(
            appointment_date__gte=self.start_date.date(),
            appointment_date__lte=self.end_date.date(),
        )
        
        if self.facility:
            qs = qs.filter(facility=self.facility)
        
        # By hour of day
        by_hour = qs.annotate(
            hour=ExtractHour('start_time')
        ).values('hour').annotate(
            total=Count('id'),
            no_show=Count('id', filter=Q(status='no_show')),
        ).order_by('hour')
        
        hour_data = [
            {
                'hour': item['hour'],
                'total': item['total'],
                'no_show': item['no_show'],
                'rate': round(item['no_show'] / item['total'] * 100, 2) if item['total'] > 0 else 0,
            }
            for item in by_hour
        ]
        
        # By day of week (0=Sunday, 6=Saturday)
        by_weekday = qs.annotate(
            weekday=ExtractWeekDay('appointment_date')
        ).values('weekday').annotate(
            total=Count('id'),
            no_show=Count('id', filter=Q(status='no_show')),
        ).order_by('weekday')
        
        weekday_names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
        weekday_data = [
            {
                'weekday': weekday_names[item['weekday'] - 1],  # Django uses 1-7, adjust to 0-6
                'total': item['total'],
                'no_show': item['no_show'],
                'rate': round(item['no_show'] / item['total'] * 100, 2) if item['total'] > 0 else 0,
            }
            for item in by_weekday
        ]
        
        return {
            'by_hour': hour_data,
            'by_weekday': weekday_data,
        }
    
    def get_patient_kpis(self):
        """
        Get patient-related metrics.
        
        Returns:
            dict: Patient KPIs
        """
        # Total active patients
        qs = PatientProfile.objects.filter(is_active=True)
        
        if self.facility:
            qs = qs.filter(facility=self.facility)
        
        total_patients = qs.count()
        
        # New patients in period
        new_patients = qs.filter(
            created_at__gte=self.start_date,
            created_at__lte=self.end_date,
        ).count()
        
        # Portal usage
        portal_enabled = qs.filter(portal_access_enabled=True).count()
        portal_active = qs.filter(
            portal_last_access__gte=self.start_date,
            portal_last_access__lte=self.end_date,
        ).count()
        
        # Demographics
        gender_dist = qs.values('gender').annotate(count=Count('id'))
        
        return {
            'total_patients': total_patients,
            'new_patients': new_patients,
            'portal_enabled': portal_enabled,
            'portal_active': portal_active,
            'portal_usage_rate': round(portal_active / portal_enabled * 100, 2) if portal_enabled > 0 else 0,
            'gender_distribution': {item['gender']: item['count'] for item in gender_dist},
        }
    
    def get_ml_model_metrics(self):
        """
        Get ML model performance metrics.
        
        Returns:
            dict: ML model metrics
        """
        # Get latest active model
        latest_model = MLModel.objects.filter(
            is_active=True,
            model_type='no_show_prediction'
        ).order_by('-training_start_date').first()
        
        if not latest_model:
            return {
                'model_deployed': False,
                'message': 'No ML model deployed yet',
            }
        
        # Get prediction statistics
        predictions = MLPrediction.objects.filter(
            model=latest_model,
            prediction_timestamp__gte=self.start_date,
            prediction_timestamp__lte=self.end_date,
        )
        
        total_predictions = predictions.count()
        # Note: predicted_probability is stored in prediction_output JSON
        # For now, we'll just count total predictions
        # High/medium/low risk would need to parse prediction_output
        
        # Get model performance metrics
        performance = {
            'accuracy': latest_model.accuracy,
            'precision': latest_model.precision,
            'recall': latest_model.recall,
            'f1_score': latest_model.f1_score,
            'auc_roc': latest_model.auc_roc,
        }
        
        return {
            'model_deployed': True,
            'model_id': str(latest_model.id),
            'model_version': latest_model.version,
            'trained_at': latest_model.training_start_date.isoformat() if latest_model.training_start_date else None,
            'accuracy': performance.get('accuracy'),
            'precision': performance.get('precision'),
            'recall': performance.get('recall'),
            'f1_score': performance.get('f1_score'),
            'auc_roc': performance.get('auc_roc'),
            'predictions_total': total_predictions,
            'predictions_high_risk': 0,  # Would need to parse prediction_output
            'predictions_medium_risk': 0,
            'predictions_low_risk': 0,
        }
    
    def get_revenue_impact(self, avg_appointment_cost=500):
        """
        Calculate revenue impact of no-shows and cancellations.
        
        Args:
            avg_appointment_cost: Average revenue per appointment (ETB)
        
        Returns:
            dict: Revenue metrics
        """
        kpis = self.get_appointment_kpis()
        
        no_show_count = kpis['no_show']
        cancelled_count = kpis['cancelled']
        completed_count = kpis['completed']
        
        # Lost revenue from no-shows (assume 100% loss)
        lost_revenue_no_show = no_show_count * avg_appointment_cost
        
        # Lost revenue from cancellations (assume 50% loss if late cancellation)
        lost_revenue_cancelled = cancelled_count * avg_appointment_cost * 0.5
        
        # Actual revenue from completed appointments
        actual_revenue = completed_count * avg_appointment_cost
        
        # Potential revenue if all appointments completed
        potential_revenue = (completed_count + no_show_count + cancelled_count) * avg_appointment_cost
        
        # Revenue recovery opportunity
        recovery_opportunity = lost_revenue_no_show + lost_revenue_cancelled
        
        return {
            'actual_revenue': round(actual_revenue, 2),
            'potential_revenue': round(potential_revenue, 2),
            'lost_revenue_no_show': round(lost_revenue_no_show, 2),
            'lost_revenue_cancelled': round(lost_revenue_cancelled, 2),
            'total_lost_revenue': round(lost_revenue_no_show + lost_revenue_cancelled, 2),
            'revenue_recovery_opportunity': round(recovery_opportunity, 2),
            'revenue_capture_rate': round(actual_revenue / potential_revenue * 100, 2) if potential_revenue > 0 else 0,
            'currency': 'ETB',
        }
    
    def get_complete_dashboard(self):
        """
        Get all dashboard metrics in one call.
        
        Returns:
            dict: Complete dashboard data
        """
        return {
            'generated_at': timezone.now().isoformat(),
            'period': {
                'start': self.start_date.isoformat(),
                'end': self.end_date.isoformat(),
            },
            'facility': self.facility.name if self.facility else 'All Facilities',
            'appointments': self.get_appointment_kpis(),
            'appointment_trends': self.get_appointment_trends(days=30),
            'no_show_patterns': self.get_no_show_by_time(),
            'patients': self.get_patient_kpis(),
            'ml_model': self.get_ml_model_metrics(),
            'revenue': self.get_revenue_impact(),
        }
