"""
Appointment models with AI-powered smart scheduling.
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import BaseModel, FacilityScopedModel


class AppointmentType(BaseModel):
    """
    Types of appointments with duration and requirements.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, help_text="Appointment type name")
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    
    # Duration
    default_duration_minutes = models.IntegerField(
        validators=[MinValueValidator(5), MaxValueValidator(480)],
        help_text="Default appointment duration in minutes"
    )
    
    # Requirements
    requires_preparation = models.BooleanField(default=False)
    preparation_instructions = models.TextField(blank=True)
    requires_fasting = models.BooleanField(default=False)
    
    # Scheduling
    can_be_scheduled_online = models.BooleanField(default=True)
    buffer_time_before = models.IntegerField(default=0, help_text="Buffer minutes before")
    buffer_time_after = models.IntegerField(default=0, help_text="Buffer minutes after")
    
    # Priority
    priority_score = models.IntegerField(
        default=50,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text="Higher score = higher priority (1-100)"
    )
    
    class Meta:
        db_table = 'appointments_type'
        verbose_name = 'Appointment Type'
        verbose_name_plural = 'Appointment Types'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class ProviderAvailability(FacilityScopedModel):
    """
    Provider availability schedule with AI optimization.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    provider = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='availability_schedules',
        limit_choices_to={'user_roles__role__code__in': ['doctor', 'nurse']},
        help_text="Healthcare provider"
    )
    
    # Schedule
    day_of_week = models.IntegerField(
        choices=[
            (0, 'Monday'),
            (1, 'Tuesday'),
            (2, 'Wednesday'),
            (3, 'Thursday'),
            (4, 'Friday'),
            (5, 'Saturday'),
            (6, 'Sunday'),
        ],
        help_text="Day of week (0=Monday)"
    )
    start_time = models.TimeField(help_text="Start time")
    end_time = models.TimeField(help_text="End time")
    
    # Date range
    effective_from = models.DateField(help_text="Effective from date")
    effective_until = models.DateField(null=True, blank=True, help_text="Effective until date")
    
    # Appointment settings
    appointment_types = models.ManyToManyField(
        AppointmentType,
        related_name='available_providers',
        help_text="Types of appointments provider can handle"
    )
    max_appointments_per_slot = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Max concurrent appointments"
    )
    
    # AI optimization data
    typical_no_show_rate = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Historical no-show rate (0.0-1.0)"
    )
    average_running_late_minutes = models.IntegerField(
        default=0,
        help_text="Average minutes running late"
    )
    
    class Meta:
        db_table = 'appointments_provider_availability'
        verbose_name = 'Provider Availability'
        verbose_name_plural = 'Provider Availabilities'
        ordering = ['provider', 'day_of_week', 'start_time']
        indexes = [
            models.Index(fields=['provider', 'day_of_week']),
            models.Index(fields=['facility', 'is_active']),
        ]
    
    def __str__(self):
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        return f"{self.provider.get_full_name()} - {days[self.day_of_week]} {self.start_time}-{self.end_time}"


class Appointment(FacilityScopedModel):
    """
    Patient appointment with AI-powered scheduling.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Participants
    patient = models.ForeignKey(
        'patients.PatientProfile',
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    provider = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='appointments_as_provider',
        help_text="Healthcare provider"
    )
    
    # Appointment details
    appointment_type = models.ForeignKey(
        AppointmentType,
        on_delete=models.PROTECT,
        related_name='appointments'
    )
    appointment_date = models.DateField(help_text="Appointment date")
    start_time = models.TimeField(help_text="Start time")
    end_time = models.TimeField(help_text="End time")
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('scheduled', 'Scheduled'),
            ('confirmed', 'Confirmed'),
            ('checked_in', 'Checked In'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
            ('no_show', 'No Show'),
            ('rescheduled', 'Rescheduled'),
        ],
        default='scheduled'
    )
    
    # Details
    chief_complaint = models.TextField(blank=True, help_text="Patient's main concern")
    notes = models.TextField(blank=True, help_text="Additional notes")
    
    # AI prediction data
    no_show_risk_score = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI-predicted no-show probability (0.0-1.0)"
    )
    no_show_risk_factors = models.JSONField(
        default=dict,
        blank=True,
        help_text="Factors contributing to no-show risk"
    )
    
    # Reminders
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    confirmation_requested_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    confirmed_by = models.CharField(max_length=50, blank=True, help_text="Confirmation method")
    
    # Check-in
    checked_in_at = models.DateTimeField(null=True, blank=True)
    actual_start_time = models.TimeField(null=True, blank=True)
    actual_end_time = models.TimeField(null=True, blank=True)
    
    # Cancellation
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancelled_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cancelled_appointments'
    )
    cancellation_reason = models.TextField(blank=True)
    
    # Created by
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_appointments'
    )
    
    class Meta:
        db_table = 'appointments_appointment'
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'
        ordering = ['appointment_date', 'start_time']
        indexes = [
            models.Index(fields=['patient', 'appointment_date']),
            models.Index(fields=['provider', 'appointment_date']),
            models.Index(fields=['facility', 'appointment_date', 'status']),
            models.Index(fields=['status', 'appointment_date']),
        ]
    
    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.appointment_date} {self.start_time}"
    
    def get_duration_minutes(self):
        """Calculate appointment duration in minutes."""
        from datetime import datetime, timedelta
        start = datetime.combine(datetime.today(), self.start_time)
        end = datetime.combine(datetime.today(), self.end_time)
        return int((end - start).total_seconds() / 60)
    
    def is_upcoming(self):
        """Check if appointment is in the future."""
        from django.utils import timezone
        from datetime import datetime
        appointment_datetime = datetime.combine(
            self.appointment_date,
            self.start_time
        )
        return appointment_datetime > timezone.now() and self.status in ['scheduled', 'confirmed']


class WaitlistEntry(FacilityScopedModel):
    """
    Waitlist for appointment slots with AI-powered matching.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        'patients.PatientProfile',
        on_delete=models.CASCADE,
        related_name='waitlist_entries'
    )
    
    # Preferences
    appointment_type = models.ForeignKey(
        AppointmentType,
        on_delete=models.CASCADE,
        related_name='waitlist_entries'
    )
    preferred_provider = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='waitlist_requests'
    )
    earliest_acceptable_date = models.DateField()
    latest_acceptable_date = models.DateField()
    preferred_times = models.JSONField(
        default=list,
        help_text="List of preferred time ranges"
    )
    
    # Priority
    priority = models.CharField(
        max_length=20,
        choices=[
            ('routine', 'Routine'),
            ('urgent', 'Urgent'),
            ('emergency', 'Emergency'),
        ],
        default='routine'
    )
    urgency_score = models.IntegerField(
        default=50,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        help_text="AI-calculated urgency (1-100)"
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('matched', 'Matched'),
            ('expired', 'Expired'),
            ('cancelled', 'Cancelled'),
        ],
        default='active'
    )
    
    # Matching
    matched_appointment = models.OneToOneField(
        Appointment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='waitlist_match'
    )
    matched_at = models.DateTimeField(null=True, blank=True)
    
    # Contact preferences
    notify_via_sms = models.BooleanField(default=True)
    notify_via_email = models.BooleanField(default=True)
    notify_via_portal = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'appointments_waitlist'
        verbose_name = 'Waitlist Entry'
        verbose_name_plural = 'Waitlist Entries'
        ordering = ['-urgency_score', 'created_at']
    
    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.appointment_type.name}"


class SchedulingRule(BaseModel):
    """
    Business rules for appointment scheduling with AI learning.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    
    rule_type = models.CharField(
        max_length=50,
        choices=[
            ('time_restriction', 'Time Restriction'),
            ('provider_preference', 'Provider Preference'),
            ('patient_history', 'Patient History Based'),
            ('resource_constraint', 'Resource Constraint'),
            ('overbooking_policy', 'Overbooking Policy'),
        ]
    )
    
    # Rule configuration
    rule_config = models.JSONField(
        help_text="JSON configuration for the rule"
    )
    
    # ML parameters
    is_ml_optimized = models.BooleanField(
        default=False,
        help_text="Rule parameters are ML-optimized"
    )
    ml_confidence = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )
    last_ml_update = models.DateTimeField(null=True, blank=True)
    
    # Priority
    priority_order = models.IntegerField(
        default=100,
        help_text="Lower number = higher priority"
    )
    
    class Meta:
        db_table = 'appointments_scheduling_rule'
        verbose_name = 'Scheduling Rule'
        verbose_name_plural = 'Scheduling Rules'
        ordering = ['priority_order', 'name']
    
    def __str__(self):
        return self.name


class AppointmentReminder(models.Model):
    """
    Automated appointment reminders.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='reminders'
    )
    
    reminder_type = models.CharField(
        max_length=20,
        choices=[
            ('sms', 'SMS'),
            ('email', 'Email'),
            ('portal', 'Portal Notification'),
            ('phone_call', 'Phone Call'),
        ]
    )
    
    # Timing
    scheduled_send_time = models.DateTimeField()
    actual_sent_time = models.DateTimeField(null=True, blank=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('sent', 'Sent'),
            ('failed', 'Failed'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    
    # Content
    message_content = models.TextField()
    
    # Delivery
    delivery_status = models.CharField(max_length=100, blank=True)
    failure_reason = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'appointments_reminder'
        verbose_name = 'Appointment Reminder'
        verbose_name_plural = 'Appointment Reminders'
        ordering = ['scheduled_send_time']
    
    def __str__(self):
        return f"{self.reminder_type} reminder for {self.appointment}"
