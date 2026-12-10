"""
Telemedicine models for virtual consultations.

Supports video calls, waiting room, vital signs, prescriptions, notes.
"""
import uuid
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import BaseModel, FacilityScopedModel


class VideoConsultation(FacilityScopedModel):
    """
    Video consultation session between patient and provider.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Participants
    patient = models.ForeignKey(
        'patients.PatientProfile',
        on_delete=models.CASCADE,
        related_name='video_consultations'
    )
    provider = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='video_consultations_as_provider',
        help_text="Healthcare provider conducting consultation"
    )
    
    # Related appointment (optional)
    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='video_consultations',
        help_text="Related in-person or virtual appointment"
    )
    
    # Consultation details
    consultation_type = models.CharField(
        max_length=50,
        choices=[
            ('initial', 'Initial Consultation'),
            ('follow_up', 'Follow-up'),
            ('urgent_care', 'Urgent Care'),
            ('specialist', 'Specialist Consultation'),
            ('mental_health', 'Mental Health'),
            ('chronic_care', 'Chronic Care Management'),
        ],
        default='initial'
    )
    
    chief_complaint = models.TextField(
        blank=True,
        help_text="Patient's main concern or reason for consultation"
    )
    
    # Scheduling
    scheduled_start = models.DateTimeField(
        help_text="Scheduled start time"
    )
    scheduled_duration_minutes = models.IntegerField(
        default=30,
        validators=[MinValueValidator(5), MaxValueValidator(240)],
        help_text="Scheduled duration in minutes"
    )
    
    # Session tracking
    actual_start_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When consultation actually started"
    )
    actual_end_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When consultation actually ended"
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('scheduled', 'Scheduled'),
            ('waiting', 'Patient Waiting'),
            ('ready', 'Ready to Start'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
            ('no_show', 'No Show'),
            ('technical_issue', 'Technical Issue'),
        ],
        default='scheduled'
    )
    
    # Video platform details
    platform = models.CharField(
        max_length=50,
        choices=[
            ('webrtc', 'WebRTC'),
            ('zoom', 'Zoom'),
            ('teams', 'Microsoft Teams'),
            ('meet', 'Google Meet'),
            ('custom', 'Custom Platform'),
        ],
        default='webrtc'
    )
    
    room_id = models.CharField(
        max_length=255,
        help_text="Video room/session identifier"
    )
    
    meeting_url = models.URLField(
        blank=True,
        help_text="URL for external platforms (Zoom, Teams, etc.)"
    )
    
    access_token_patient = models.TextField(
        blank=True,
        help_text="Patient's access token for video session"
    )
    
    access_token_provider = models.TextField(
        blank=True,
        help_text="Provider's access token for video session"
    )
    
    # Recording
    is_recorded = models.BooleanField(
        default=False,
        help_text="Whether session is being recorded"
    )
    
    recording_consent_patient = models.BooleanField(
        default=False,
        help_text="Patient consented to recording"
    )
    
    recording_url = models.URLField(
        blank=True,
        help_text="URL to recorded session (if recorded)"
    )
    
    # Quality metrics
    video_quality_rating = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Video quality rating (1-5)"
    )
    
    audio_quality_rating = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Audio quality rating (1-5)"
    )
    
    connection_issues = models.BooleanField(
        default=False,
        help_text="Whether there were connection issues"
    )
    
    technical_notes = models.TextField(
        blank=True,
        help_text="Notes about technical issues"
    )
    
    # Patient satisfaction
    patient_satisfaction_rating = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Patient satisfaction rating (1-5)"
    )
    
    patient_feedback = models.TextField(
        blank=True,
        help_text="Patient feedback about the consultation"
    )
    
    # Billing
    billed_duration_minutes = models.IntegerField(
        null=True,
        blank=True,
        help_text="Duration to bill for (may differ from actual)"
    )
    
    billing_code = models.CharField(
        max_length=50,
        blank=True,
        help_text="CPT/billing code for telemedicine visit"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata (browser info, device info, etc.)"
    )
    
    class Meta:
        db_table = 'telemedicine_video_consultation'
        verbose_name = 'Video Consultation'
        verbose_name_plural = 'Video Consultations'
        ordering = ['-scheduled_start']
        indexes = [
            models.Index(fields=['patient', 'scheduled_start']),
            models.Index(fields=['provider', 'scheduled_start']),
            models.Index(fields=['facility', 'status', 'scheduled_start']),
            models.Index(fields=['status', 'scheduled_start']),
            models.Index(fields=['room_id']),
        ]
    
    def __str__(self):
        return f"Video: {self.patient.user.get_full_name()} - {self.provider.get_full_name()} on {self.scheduled_start}"
    
    def get_actual_duration_minutes(self):
        """Calculate actual consultation duration."""
        if self.actual_start_time and self.actual_end_time:
            duration = self.actual_end_time - self.actual_start_time
            return int(duration.total_seconds() / 60)
        return None
    
    def start_consultation(self):
        """Mark consultation as started."""
        self.status = 'in_progress'
        self.actual_start_time = timezone.now()
        self.save(update_fields=['status', 'actual_start_time'])
    
    def end_consultation(self):
        """Mark consultation as completed."""
        self.status = 'completed'
        self.actual_end_time = timezone.now()
        self.save(update_fields=['status', 'actual_end_time'])
    
    def is_in_progress(self):
        """Check if consultation is currently in progress."""
        return self.status == 'in_progress'


class VirtualWaitingRoom(models.Model):
    """
    Virtual waiting room for patients before consultation.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    consultation = models.OneToOneField(
        VideoConsultation,
        on_delete=models.CASCADE,
        related_name='waiting_room'
    )
    
    # Entry tracking
    patient_joined_at = models.DateTimeField(
        help_text="When patient entered waiting room"
    )
    
    patient_ready = models.BooleanField(
        default=False,
        help_text="Patient has completed pre-visit checks"
    )
    
    # Pre-visit questionnaire
    questionnaire_completed = models.BooleanField(
        default=False,
        help_text="Patient completed pre-visit questionnaire"
    )
    
    questionnaire_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Responses to pre-visit questions"
    )
    
    # Technical checks
    video_test_passed = models.BooleanField(
        default=False,
        help_text="Video test successful"
    )
    
    audio_test_passed = models.BooleanField(
        default=False,
        help_text="Audio test successful"
    )
    
    browser_compatible = models.BooleanField(
        default=True,
        help_text="Browser supports video consultation"
    )
    
    # Wait time tracking
    estimated_wait_minutes = models.IntegerField(
        default=0,
        help_text="Estimated wait time in minutes"
    )
    
    queue_position = models.IntegerField(
        default=1,
        help_text="Position in provider's queue"
    )
    
    # Notifications sent
    provider_notified = models.BooleanField(
        default=False,
        help_text="Provider notified that patient is ready"
    )
    
    provider_notified_at = models.DateTimeField(
        null=True,
        blank=True
    )
    
    # Patient status
    patient_still_waiting = models.BooleanField(
        default=True,
        help_text="Patient still in waiting room"
    )
    
    patient_left_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When patient left waiting room"
    )
    
    class Meta:
        db_table = 'telemedicine_waiting_room'
        verbose_name = 'Virtual Waiting Room'
        verbose_name_plural = 'Virtual Waiting Rooms'
        ordering = ['patient_joined_at']
    
    def __str__(self):
        return f"Waiting: {self.consultation.patient.user.get_full_name()}"
    
    def mark_ready(self):
        """Mark patient as ready for consultation."""
        self.patient_ready = True
        self.save(update_fields=['patient_ready'])
        
        # Notify provider if not already notified
        if not self.provider_notified:
            self.notify_provider()
    
    def notify_provider(self):
        """Send notification to provider."""
        from apps.notifications.services import NotificationService
        
        NotificationService.create_notification(
            recipient=self.consultation.provider,
            channel='push',
            message=f"Patient {self.consultation.patient.user.get_full_name()} is ready for video consultation",
            subject="Patient Ready",
            priority='high',
            category='clinical',
            entity_type='video_consultation',
            entity_id=self.consultation.id,
            send_immediately=True
        )
        
        self.provider_notified = True
        self.provider_notified_at = timezone.now()
        self.save(update_fields=['provider_notified', 'provider_notified_at'])


class ConsultationNote(BaseModel):
    """
    Clinical notes from video consultation.
    Similar to encounter notes but for telemedicine.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    consultation = models.ForeignKey(
        VideoConsultation,
        on_delete=models.CASCADE,
        related_name='notes'
    )
    
    # SOAP format
    subjective = models.TextField(
        blank=True,
        help_text="Subjective: Patient's description of symptoms"
    )
    
    objective = models.TextField(
        blank=True,
        help_text="Objective: Provider's observations and exam findings"
    )
    
    assessment = models.TextField(
        blank=True,
        help_text="Assessment: Provider's diagnosis or impression"
    )
    
    plan = models.TextField(
        blank=True,
        help_text="Plan: Treatment plan and next steps"
    )
    
    # Additional sections
    history_of_present_illness = models.TextField(blank=True)
    review_of_systems = models.TextField(blank=True)
    past_medical_history = models.TextField(blank=True)
    medications_reviewed = models.TextField(blank=True)
    allergies_reviewed = models.TextField(blank=True)
    
    # Diagnosis codes
    diagnoses = models.JSONField(
        default=list,
        blank=True,
        help_text="List of ICD-10 diagnosis codes"
    )
    
    # Follow-up
    follow_up_required = models.BooleanField(default=False)
    follow_up_timeframe = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., '2 weeks', '1 month'"
    )
    
    # Provider signature
    signed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.PROTECT,
        related_name='signed_consultation_notes'
    )
    
    signed_at = models.DateTimeField(
        help_text="When note was signed/finalized"
    )
    
    class Meta:
        db_table = 'telemedicine_consultation_note'
        verbose_name = 'Consultation Note'
        verbose_name_plural = 'Consultation Notes'
        ordering = ['-signed_at']
    
    def __str__(self):
        return f"Note for {self.consultation}"


class VitalSigns(models.Model):
    """
    Vital signs captured during or before video consultation.
    Can be self-reported or from connected devices.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    consultation = models.ForeignKey(
        VideoConsultation,
        on_delete=models.CASCADE,
        related_name='vital_signs'
    )
    
    # Timestamp
    recorded_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When vitals were recorded"
    )
    
    # Data source
    source = models.CharField(
        max_length=50,
        choices=[
            ('self_reported', 'Self-Reported by Patient'),
            ('home_device', 'Home Medical Device'),
            ('wearable', 'Wearable Device'),
            ('provider_measured', 'Measured by Provider'),
        ],
        default='self_reported'
    )
    
    device_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Name of device used (if applicable)"
    )
    
    # Vital signs
    temperature_celsius = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        null=True,
        blank=True,
        help_text="Body temperature in Celsius"
    )
    
    blood_pressure_systolic = models.IntegerField(
        null=True,
        blank=True,
        help_text="Systolic BP (mmHg)"
    )
    
    blood_pressure_diastolic = models.IntegerField(
        null=True,
        blank=True,
        help_text="Diastolic BP (mmHg)"
    )
    
    heart_rate_bpm = models.IntegerField(
        null=True,
        blank=True,
        help_text="Heart rate (beats per minute)"
    )
    
    respiratory_rate = models.IntegerField(
        null=True,
        blank=True,
        help_text="Respiratory rate (breaths per minute)"
    )
    
    oxygen_saturation = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Oxygen saturation (%)"
    )
    
    weight_kg = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Weight in kilograms"
    )
    
    height_cm = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        help_text="Height in centimeters"
    )
    
    # Calculated BMI
    bmi = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        null=True,
        blank=True,
        help_text="Body Mass Index"
    )
    
    # Blood glucose
    blood_glucose_mgdl = models.IntegerField(
        null=True,
        blank=True,
        help_text="Blood glucose (mg/dL)"
    )
    
    # Pain level
    pain_level = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        help_text="Pain level (0-10 scale)"
    )
    
    # Notes
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about vital signs"
    )
    
    # Flags
    out_of_normal_range = models.BooleanField(
        default=False,
        help_text="Any vital sign is out of normal range"
    )
    
    class Meta:
        db_table = 'telemedicine_vital_signs'
        verbose_name = 'Vital Signs'
        verbose_name_plural = 'Vital Signs'
        ordering = ['-recorded_at']
    
    def __str__(self):
        return f"Vitals for {self.consultation} at {self.recorded_at}"
    
    def calculate_bmi(self):
        """Calculate BMI from weight and height."""
        if self.weight_kg and self.height_cm:
            height_m = self.height_cm / 100
            self.bmi = round(self.weight_kg / (height_m ** 2), 1)
            return self.bmi
        return None
    
    def save(self, *args, **kwargs):
        """Auto-calculate BMI on save."""
        if self.weight_kg and self.height_cm and not self.bmi:
            self.calculate_bmi()
        super().save(*args, **kwargs)


class ScreenShare(models.Model):
    """
    Screen sharing session during video consultation.
    For sharing educational materials, images, test results, etc.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    consultation = models.ForeignKey(
        VideoConsultation,
        on_delete=models.CASCADE,
        related_name='screen_shares'
    )
    
    # Session details
    shared_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='screen_shares'
    )
    
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    # Content type
    content_type = models.CharField(
        max_length=50,
        choices=[
            ('document', 'Document/PDF'),
            ('image', 'Medical Image'),
            ('screen', 'Provider Screen'),
            ('whiteboard', 'Digital Whiteboard'),
            ('educational', 'Educational Material'),
        ],
        default='screen'
    )
    
    # File reference (if applicable)
    file_url = models.URLField(blank=True)
    file_name = models.CharField(max_length=255, blank=True)
    
    # Description
    description = models.TextField(
        blank=True,
        help_text="What was shared and discussed"
    )
    
    class Meta:
        db_table = 'telemedicine_screen_share'
        verbose_name = 'Screen Share'
        verbose_name_plural = 'Screen Shares'
        ordering = ['-started_at']
    
    def __str__(self):
        return f"Screen share by {self.shared_by.get_full_name()} - {self.content_type}"


class ConsultationPrescription(BaseModel):
    """
    Prescriptions issued during video consultation.
    Links to main prescription system.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    consultation = models.ForeignKey(
        VideoConsultation,
        on_delete=models.CASCADE,
        related_name='prescriptions'
    )
    
    # Link to main prescription (will be connected when prescriptions app is created)
    # TODO: Uncomment when prescriptions app exists
    # prescription = models.ForeignKey(
    #     'prescriptions.Prescription',
    #     on_delete=models.SET_NULL,
    #     null=True,
    #     blank=True,
    #     related_name='telemedicine_consultations'
    # )
    
    # Quick prescription details (before full prescription created)
    medication_name = models.CharField(max_length=255)
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    duration = models.CharField(max_length=100)
    instructions = models.TextField(blank=True)
    
    # Status
    sent_to_pharmacy = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'telemedicine_consultation_prescription'
        verbose_name = 'Consultation Prescription'
        verbose_name_plural = 'Consultation Prescriptions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.medication_name} for {self.consultation.patient.user.get_full_name()}"
