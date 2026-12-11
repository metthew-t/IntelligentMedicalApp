"""
Laboratory management models.

Supports:
- Lab test ordering
- Specimen collection
- Result entry and management
- Reference ranges
- Critical result alerts
- Quality control
"""
import uuid
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from apps.core.models import BaseModel, FacilityScopedModel


class LabTest(BaseModel):
    """
    Master lab test catalog.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Identification
    code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Test code (LOINC, internal code, etc.)"
    )
    name = models.CharField(max_length=255)
    short_name = models.CharField(max_length=100, blank=True)
    
    # Classification
    category = models.CharField(
        max_length=100,
        choices=[
            ('hematology', 'Hematology'),
            ('chemistry', 'Clinical Chemistry'),
            ('microbiology', 'Microbiology'),
            ('immunology', 'Immunology'),
            ('pathology', 'Pathology'),
            ('molecular', 'Molecular'),
            ('urinalysis', 'Urinalysis'),
            ('coagulation', 'Coagulation'),
            ('other', 'Other'),
        ],
        default='chemistry'
    )
    
    # Specimen requirements
    specimen_type = models.CharField(
        max_length=100,
        help_text="e.g., blood, urine, stool, CSF"
    )
    specimen_volume = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., 5mL, 10mL"
    )
    container_type = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., red top, lavender top, sterile container"
    )
    
    # Collection requirements
    fasting_required = models.BooleanField(default=False)
    special_instructions = models.TextField(blank=True)
    
    # Processing
    turnaround_time_hours = models.IntegerField(
        default=24,
        help_text="Typical turnaround time in hours"
    )
    stat_available = models.BooleanField(
        default=False,
        help_text="STAT (urgent) processing available"
    )
    
    # Reference range (default, can be overridden per patient demographics)
    reference_range_text = models.CharField(
        max_length=255,
        blank=True,
        help_text="e.g., '70-100 mg/dL'"
    )
    reference_range_min = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    reference_range_max = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    unit = models.CharField(
        max_length=50,
        blank=True,
        help_text="Unit of measurement"
    )
    
    # Critical values
    critical_low = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Critical low value requiring notification"
    )
    critical_high = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Critical high value requiring notification"
    )
    
    # Pricing and insurance
    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Cost in ETB"
    )
    cpt_code = models.CharField(
        max_length=20,
        blank=True,
        help_text="CPT code for billing"
    )
    
    # Availability
    is_active = models.BooleanField(default=True)
    requires_approval = models.BooleanField(
        default=False,
        help_text="Requires special approval before ordering"
    )
    
    # Description
    description = models.TextField(blank=True)
    clinical_significance = models.TextField(blank=True)
    
    class Meta:
        db_table = 'laboratory_lab_test'
        verbose_name = 'Lab Test'
        verbose_name_plural = 'Lab Tests'
        ordering = ['category', 'name']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['name']),
        ]
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class LabOrder(FacilityScopedModel):
    """
    Lab test order/requisition.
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
        related_name='lab_orders'
    )
    ordering_provider = models.ForeignKey(
        'accounts.User',
        on_delete=models.PROTECT,
        related_name='lab_orders_placed'
    )
    
    # Related encounter/appointment
    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lab_orders'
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
    diagnosis = models.TextField(
        blank=True,
        help_text="Clinical indication for tests"
    )
    diagnosis_codes = models.JSONField(
        default=list,
        blank=True,
        help_text="ICD-10 diagnosis codes"
    )
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('scheduled', 'Scheduled'),
            ('collected', 'Specimen Collected'),
            ('received', 'Received in Lab'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    
    # Scheduling
    scheduled_collection_time = models.DateTimeField(
        null=True,
        blank=True
    )
    
    # Collection
    collected_at = models.DateTimeField(null=True, blank=True)
    collected_by = models.CharField(max_length=255, blank=True)
    
    # Lab processing
    received_in_lab_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Notes
    special_instructions = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    
    class Meta:
        db_table = 'laboratory_lab_order'
        verbose_name = 'Lab Order'
        verbose_name_plural = 'Lab Orders'
        ordering = ['-ordered_at']
        indexes = [
            models.Index(fields=['patient', 'ordered_at']),
            models.Index(fields=['ordering_provider', 'ordered_at']),
            models.Index(fields=['facility', 'status']),
            models.Index(fields=['order_number']),
            models.Index(fields=['status', 'ordered_at']),
        ]
    
    def __str__(self):
        return f"Lab Order {self.order_number} - {self.patient.user.get_full_name()}"
    
    def mark_collected(self, collected_by_name):
        """Mark specimens as collected."""
        self.status = 'collected'
        self.collected_at = timezone.now()
        self.collected_by = collected_by_name
        self.save(update_fields=['status', 'collected_at', 'collected_by'])
    
    def mark_received(self):
        """Mark as received in lab."""
        self.status = 'received'
        self.received_in_lab_at = timezone.now()
        self.save(update_fields=['status', 'received_in_lab_at'])


class LabOrderItem(BaseModel):
    """
    Individual test on a lab order.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    order = models.ForeignKey(
        LabOrder,
        on_delete=models.CASCADE,
        related_name='items'
    )
    test = models.ForeignKey(
        LabTest,
        on_delete=models.PROTECT,
        related_name='order_items'
    )
    
    # Status for individual test
    status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('collected', 'Specimen Collected'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    
    # Specimen
    specimen_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="Specimen/barcode ID"
    )
    specimen_quality = models.CharField(
        max_length=50,
        choices=[
            ('acceptable', 'Acceptable'),
            ('hemolyzed', 'Hemolyzed'),
            ('clotted', 'Clotted'),
            ('insufficient', 'Insufficient Volume'),
            ('contaminated', 'Contaminated'),
            ('other', 'Other'),
        ],
        blank=True
    )
    
    # Notes
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'laboratory_lab_order_item'
        verbose_name = 'Lab Order Item'
        verbose_name_plural = 'Lab Order Items'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.test.name} for {self.order.order_number}"


class LabResult(BaseModel):
    """
    Lab test result.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    order_item = models.OneToOneField(
        LabOrderItem,
        on_delete=models.CASCADE,
        related_name='result'
    )
    
    # Result value
    result_value = models.CharField(
        max_length=255,
        help_text="Numeric or text result"
    )
    result_numeric = models.DecimalField(
        max_digits=15,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Numeric value for calculations"
    )
    unit = models.CharField(max_length=50, blank=True)
    
    # Reference range (can override test defaults)
    reference_range = models.CharField(
        max_length=255,
        blank=True
    )
    
    # Interpretation
    abnormal_flag = models.CharField(
        max_length=20,
        choices=[
            ('normal', 'Normal'),
            ('low', 'Low'),
            ('high', 'High'),
            ('critical_low', 'Critical Low'),
            ('critical_high', 'Critical High'),
            ('abnormal', 'Abnormal'),
        ],
        default='normal'
    )
    
    # Critical result
    is_critical = models.BooleanField(
        default=False,
        help_text="Requires immediate notification"
    )
    critical_notified_at = models.DateTimeField(
        null=True,
        blank=True
    )
    critical_notified_to = models.CharField(
        max_length=255,
        blank=True,
        help_text="Who was notified of critical result"
    )
    
    # Result details
    result_date = models.DateTimeField(default=timezone.now)
    resulted_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='lab_results_entered'
    )
    
    # Review
    reviewed = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lab_results_reviewed'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    # Notes and interpretation
    result_notes = models.TextField(blank=True)
    interpretation = models.TextField(
        blank=True,
        help_text="Clinical interpretation"
    )
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('preliminary', 'Preliminary'),
            ('final', 'Final'),
            ('corrected', 'Corrected'),
            ('cancelled', 'Cancelled'),
        ],
        default='preliminary'
    )
    
    class Meta:
        db_table = 'laboratory_lab_result'
        verbose_name = 'Lab Result'
        verbose_name_plural = 'Lab Results'
        ordering = ['-result_date']
        indexes = [
            models.Index(fields=['order_item']),
            models.Index(fields=['is_critical', 'result_date']),
            models.Index(fields=['status', 'result_date']),
        ]
    
    def __str__(self):
        return f"{self.order_item.test.name}: {self.result_value} {self.unit}"
    
    def check_critical(self):
        """Check if result is critical and notify."""
        test = self.order_item.test
        
        if self.result_numeric is not None:
            if test.critical_low is not None and self.result_numeric <= test.critical_low:
                self.is_critical = True
                self.abnormal_flag = 'critical_low'
            elif test.critical_high is not None and self.result_numeric >= test.critical_high:
                self.is_critical = True
                self.abnormal_flag = 'critical_high'
        
        if self.is_critical:
            self.save(update_fields=['is_critical', 'abnormal_flag'])
            self.send_critical_alert()
    
    def send_critical_alert(self):
        """Send critical result alert."""
        from apps.notifications.services import NotificationService
        
        order = self.order_item.order
        
        # Notify ordering provider
        NotificationService.create_notification(
            recipient=order.ordering_provider,
            channel='push',
            message=f"CRITICAL LAB RESULT: {self.order_item.test.name} = {self.result_value} {self.unit}",
            subject="Critical Lab Result",
            priority='critical',
            category='clinical',
            entity_type='lab_result',
            entity_id=self.id,
            send_immediately=True
        )
        
        self.critical_notified_at = timezone.now()
        self.critical_notified_to = order.ordering_provider.get_full_name()
        self.save(update_fields=['critical_notified_at', 'critical_notified_to'])
