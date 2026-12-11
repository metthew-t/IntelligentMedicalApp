"""
Imaging/Radiology management models.

Supports:
- Imaging order management
- Multiple modalities (X-ray, CT, MRI, Ultrasound, etc.)
- Result and report management
- Image storage references (PACS integration ready)
- Radiologist interpretation
- Critical findings alerts
"""
import uuid
from django.db import models
from django.utils import timezone
from apps.core.models import BaseModel, FacilityScopedModel


class ImagingModality(BaseModel):
    """
    Imaging modality/equipment catalog.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Identification
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    
    # Type
    modality_type = models.CharField(
        max_length=50,
        choices=[
            ('xray', 'X-Ray'),
            ('ct', 'CT Scan'),
            ('mri', 'MRI'),
            ('ultrasound', 'Ultrasound'),
            ('mammography', 'Mammography'),
            ('fluoroscopy', 'Fluoroscopy'),
            ('pet', 'PET Scan'),
            ('nuclear', 'Nuclear Medicine'),
            ('other', 'Other'),
        ]
    )
    
    # Equipment details
    manufacturer = models.CharField(max_length=255, blank=True)
    model = models.CharField(max_length=255, blank=True)
    serial_number = models.CharField(max_length=255, blank=True)
    
    # Location
    location = models.CharField(
        max_length=255,
        blank=True,
        help_text="Building/room location"
    )
    
    # Availability
    is_active = models.BooleanField(default=True)
    is_portable = models.BooleanField(default=False)
    
    # Description
    description = models.TextField(blank=True)
    
    class Meta:
        db_table = 'imaging_modality'
        verbose_name = 'Imaging Modality'
        verbose_name_plural = 'Imaging Modalities'
        ordering = ['modality_type', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.get_modality_type_display()})"


class ImagingStudy(BaseModel):
    """
    Imaging study catalog (types of studies that can be ordered).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Identification
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    short_name = models.CharField(max_length=100, blank=True)
    
    # Modality
    modality = models.ForeignKey(
        ImagingModality,
        on_delete=models.PROTECT,
        related_name='studies'
    )
    
    # Body region
    body_region = models.CharField(
        max_length=100,
        help_text="e.g., chest, abdomen, head, spine"
    )
    
    # Contrast
    requires_contrast = models.BooleanField(default=False)
    contrast_type = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., iodinated, gadolinium"
    )
    
    # Preparation
    requires_preparation = models.BooleanField(default=False)
    preparation_instructions = models.TextField(
        blank=True,
        help_text="Patient preparation instructions"
    )
    
    # Timing
    typical_duration_minutes = models.IntegerField(
        default=30,
        help_text="Typical study duration"
    )
    
    # Pricing
    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Cost in ETB"
    )
    cpt_code = models.CharField(max_length=20, blank=True)
    
    # Availability
    is_active = models.BooleanField(default=True)
    requires_approval = models.BooleanField(default=False)
    
    # Description
    description = models.TextField(blank=True)
    clinical_indications = models.TextField(blank=True)
    
    class Meta:
        db_table = 'imaging_study'
        verbose_name = 'Imaging Study'
        verbose_name_plural = 'Imaging Studies'
        ordering = ['modality', 'name']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['modality', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.modality.get_modality_type_display()})"


class ImagingOrder(FacilityScopedModel):
    """
    Imaging/radiology order.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Order identification
    order_number = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique order/requisition number"
    )
    
    # Patient and provider
    patient = models.ForeignKey(
        'patients.PatientProfile',
        on_delete=models.CASCADE,
        related_name='imaging_orders'
    )
    ordering_provider = models.ForeignKey(
        'accounts.User',
        on_delete=models.PROTECT,
        related_name='imaging_orders_placed'
    )
    
    # Study
    study = models.ForeignKey(
        ImagingStudy,
        on_delete=models.PROTECT,
        related_name='orders'
    )
    
    # Related encounter/appointment
    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='imaging_orders'
    )
    
    # Order details
    ordered_at = models.DateTimeField(default=timezone.now)
    priority = models.CharField(
        max_length=20,
        choices=[
            ('routine', 'Routine'),
            ('urgent', 'Urgent'),
            ('stat', 'STAT'),
        ],
        default='routine'
    )
    
    # Clinical information
    clinical_indication = models.TextField(
        help_text="Reason for study/clinical question"
    )
    diagnosis_codes = models.JSONField(
        default=list,
        blank=True,
        help_text="ICD-10 diagnosis codes"
    )
    relevant_history = models.TextField(
        blank=True,
        help_text="Relevant clinical history"
    )
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('scheduled', 'Scheduled'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('reported', 'Reported'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    
    # Scheduling
    scheduled_datetime = models.DateTimeField(null=True, blank=True)
    
    # Exam performance
    performed_at = models.DateTimeField(null=True, blank=True)
    performed_by = models.CharField(
        max_length=255,
        blank=True,
        help_text="Technologist who performed study"
    )
    
    # Completion
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Contrast administration
    contrast_given = models.BooleanField(default=False)
    contrast_amount_ml = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True
    )
    contrast_reaction = models.BooleanField(default=False)
    contrast_reaction_description = models.TextField(blank=True)
    
    # Notes
    special_instructions = models.TextField(blank=True)
    technologist_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'imaging_order'
        verbose_name = 'Imaging Order'
        verbose_name_plural = 'Imaging Orders'
        ordering = ['-ordered_at']
        indexes = [
            models.Index(fields=['patient', 'ordered_at']),
            models.Index(fields=['ordering_provider', 'ordered_at']),
            models.Index(fields=['facility', 'status']),
            models.Index(fields=['order_number']),
            models.Index(fields=['status', 'ordered_at']),
        ]
    
    def __str__(self):
        return f"Imaging Order {self.order_number} - {self.study.name}"
    
    def mark_completed(self):
        """Mark imaging study as completed."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'completed_at'])


class ImagingReport(BaseModel):
    """
    Radiologist interpretation report.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    order = models.OneToOneField(
        ImagingOrder,
        on_delete=models.CASCADE,
        related_name='report'
    )
    
    # Radiologist
    radiologist = models.ForeignKey(
        'accounts.User',
        on_delete=models.PROTECT,
        related_name='imaging_reports'
    )
    
    # Report content
    technique = models.TextField(
        blank=True,
        help_text="Technique used (e.g., with/without contrast)"
    )
    comparison = models.TextField(
        blank=True,
        help_text="Comparison with prior studies"
    )
    findings = models.TextField(
        help_text="Detailed findings"
    )
    impression = models.TextField(
        help_text="Impression/conclusion"
    )
    recommendations = models.TextField(
        blank=True,
        help_text="Recommendations for follow-up"
    )
    
    # Critical findings
    has_critical_findings = models.BooleanField(default=False)
    critical_findings = models.TextField(blank=True)
    critical_notified_at = models.DateTimeField(null=True, blank=True)
    critical_notified_to = models.CharField(
        max_length=255,
        blank=True
    )
    
    # Report details
    report_date = models.DateTimeField(default=timezone.now)
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('draft', 'Draft'),
            ('preliminary', 'Preliminary'),
            ('final', 'Final'),
            ('amended', 'Amended'),
        ],
        default='draft'
    )
    
    # Signature
    signed_at = models.DateTimeField(null=True, blank=True)
    
    # Addendum
    addendum = models.TextField(blank=True)
    addendum_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'imaging_report'
        verbose_name = 'Imaging Report'
        verbose_name_plural = 'Imaging Reports'
        ordering = ['-report_date']
        indexes = [
            models.Index(fields=['order']),
            models.Index(fields=['radiologist', 'report_date']),
            models.Index(fields=['status', 'report_date']),
            models.Index(fields=['has_critical_findings']),
        ]
    
    def __str__(self):
        return f"Report for {self.order.order_number}"
    
    def finalize(self):
        """Finalize and sign report."""
        self.status = 'final'
        self.signed_at = timezone.now()
        self.save(update_fields=['status', 'signed_at'])
        
        # Update order status
        self.order.status = 'reported'
        self.order.save(update_fields=['status'])
        
        # Send critical findings alert if applicable
        if self.has_critical_findings:
            self.send_critical_alert()
    
    def send_critical_alert(self):
        """Send critical findings alert."""
        from apps.notifications.services import NotificationService
        
        # Notify ordering provider
        NotificationService.create_notification(
            recipient=self.order.ordering_provider,
            channel='push',
            message=f"CRITICAL IMAGING FINDING: {self.order.study.name} - {self.critical_findings[:100]}",
            subject="Critical Imaging Finding",
            priority='critical',
            category='clinical',
            entity_type='imaging_report',
            entity_id=self.id,
            send_immediately=True
        )
        
        self.critical_notified_at = timezone.now()
        self.critical_notified_to = self.order.ordering_provider.get_full_name()
        self.save(update_fields=['critical_notified_at', 'critical_notified_to'])


class ImagingImage(BaseModel):
    """
    Reference to actual image files (PACS integration).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    order = models.ForeignKey(
        ImagingOrder,
        on_delete=models.CASCADE,
        related_name='images'
    )
    
    # Image details
    series_number = models.IntegerField(default=1)
    instance_number = models.IntegerField(default=1)
    
    # DICOM identifiers (for PACS integration)
    study_instance_uid = models.CharField(max_length=255, blank=True)
    series_instance_uid = models.CharField(max_length=255, blank=True)
    sop_instance_uid = models.CharField(max_length=255, blank=True)
    
    # File storage
    image_file = models.FileField(
        upload_to='imaging/%Y/%m/%d/',
        blank=True,
        null=True,
        help_text="Actual image file (or reference to PACS)"
    )
    thumbnail = models.ImageField(
        upload_to='imaging/thumbnails/%Y/%m/%d/',
        blank=True,
        null=True
    )
    
    # Image properties
    modality = models.CharField(max_length=50, blank=True)
    image_type = models.CharField(max_length=100, blank=True)
    
    # Description
    description = models.CharField(max_length=255, blank=True)
    
    class Meta:
        db_table = 'imaging_image'
        verbose_name = 'Imaging Image'
        verbose_name_plural = 'Imaging Images'
        ordering = ['series_number', 'instance_number']
        indexes = [
            models.Index(fields=['order', 'series_number']),
        ]
    
    def __str__(self):
        return f"Image {self.series_number}-{self.instance_number} for {self.order.order_number}"
