"""
Prescription and pharmacy management models.

Supports:
- E-prescribing workflow
- Medication management
- Pharmacy integration
- Refill management
- Drug interaction checking
- Controlled substance handling
"""
import uuid
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import BaseModel, FacilityScopedModel


class Medication(BaseModel):
    """
    Master medication/drug database.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Identification
    name = models.CharField(
        max_length=255,
        help_text="Generic or brand name"
    )
    generic_name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Generic name if brand name is used"
    )
    brand_names = models.JSONField(
        default=list,
        blank=True,
        help_text="List of brand names"
    )
    
    # Classification
    drug_class = models.CharField(
        max_length=255,
        blank=True,
        help_text="Therapeutic class (e.g., 'Antibiotic', 'Analgesic')"
    )
    category = models.CharField(
        max_length=100,
        choices=[
            ('antibiotic', 'Antibiotic'),
            ('analgesic', 'Analgesic/Pain Relief'),
            ('antihypertensive', 'Antihypertensive'),
            ('antidiabetic', 'Antidiabetic'),
            ('anticoagulant', 'Anticoagulant'),
            ('antidepressant', 'Antidepressant'),
            ('antipsychotic', 'Antipsychotic'),
            ('cardiovascular', 'Cardiovascular'),
            ('respiratory', 'Respiratory'),
            ('gastrointestinal', 'Gastrointestinal'),
            ('antiinflammatory', 'Anti-inflammatory'),
            ('vitamin', 'Vitamin/Supplement'),
            ('other', 'Other'),
        ],
        default='other'
    )
    
    # Codes and identifiers
    rxcui = models.CharField(
        max_length=50,
        blank=True,
        help_text="RxNorm Concept Unique Identifier"
    )
    ndc = models.CharField(
        max_length=50,
        blank=True,
        help_text="National Drug Code"
    )
    atc_code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Anatomical Therapeutic Chemical code"
    )
    
    # Forms and strengths
    dosage_forms = models.JSONField(
        default=list,
        help_text="Available forms: tablet, capsule, liquid, injection, etc."
    )
    strengths = models.JSONField(
        default=list,
        help_text="Available strengths: 500mg, 10mg/mL, etc."
    )
    
    # Routes of administration
    routes = models.JSONField(
        default=list,
        help_text="Routes: oral, IV, IM, topical, etc."
    )
    
    # Controlled substance
    is_controlled = models.BooleanField(
        default=False,
        help_text="DEA controlled substance"
    )
    schedule = models.CharField(
        max_length=10,
        blank=True,
        choices=[
            ('I', 'Schedule I'),
            ('II', 'Schedule II'),
            ('III', 'Schedule III'),
            ('IV', 'Schedule IV'),
            ('V', 'Schedule V'),
        ],
        help_text="DEA schedule if controlled"
    )
    
    # Safety information
    is_high_risk = models.BooleanField(
        default=False,
        help_text="High-risk medication requiring extra monitoring"
    )
    requires_monitoring = models.BooleanField(
        default=False,
        help_text="Requires lab monitoring (e.g., warfarin, lithium)"
    )
    
    # Clinical information
    indications = models.TextField(
        blank=True,
        help_text="Common uses and indications"
    )
    contraindications = models.TextField(
        blank=True,
        help_text="Contraindications"
    )
    side_effects = models.TextField(
        blank=True,
        help_text="Common side effects"
    )
    warnings = models.TextField(
        blank=True,
        help_text="Important warnings and precautions"
    )
    
    # Interactions
    drug_interactions = models.JSONField(
        default=list,
        blank=True,
        help_text="Known drug-drug interactions"
    )
    food_interactions = models.JSONField(
        default=list,
        blank=True,
        help_text="Food interactions"
    )
    
    # Availability
    is_active = models.BooleanField(
        default=True,
        help_text="Drug is available for prescribing"
    )
    is_otc = models.BooleanField(
        default=False,
        help_text="Over-the-counter (no prescription needed)"
    )
    
    class Meta:
        db_table = 'prescriptions_medication'
        verbose_name = 'Medication'
        verbose_name_plural = 'Medications'
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['generic_name']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['is_controlled']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.generic_name})" if self.generic_name else self.name


class Pharmacy(FacilityScopedModel):
    """
    Pharmacy information for prescription routing.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    name = models.CharField(max_length=255)
    license_number = models.CharField(
        max_length=100,
        unique=True,
        help_text="Pharmacy license number"
    )
    
    # Location
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='Ethiopia')
    
    # Contact
    phone = models.CharField(max_length=20)
    fax = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    
    # Operating hours
    hours_of_operation = models.JSONField(
        default=dict,
        blank=True,
        help_text="Operating hours by day of week"
    )
    
    # Services
    is_24_hour = models.BooleanField(default=False)
    accepts_e_prescriptions = models.BooleanField(default=True)
    offers_delivery = models.BooleanField(default=False)
    
    # Integration
    ncpdp_id = models.CharField(
        max_length=20,
        blank=True,
        help_text="National Council for Prescription Drug Programs ID"
    )
    npi = models.CharField(
        max_length=20,
        blank=True,
        help_text="National Provider Identifier"
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    is_preferred = models.BooleanField(
        default=False,
        help_text="Preferred pharmacy for facility"
    )
    
    # Network
    network_type = models.CharField(
        max_length=50,
        choices=[
            ('independent', 'Independent'),
            ('chain', 'Chain'),
            ('hospital', 'Hospital'),
            ('specialty', 'Specialty'),
            ('mail_order', 'Mail Order'),
        ],
        default='independent'
    )
    
    class Meta:
        db_table = 'prescriptions_pharmacy'
        verbose_name = 'Pharmacy'
        verbose_name_plural = 'Pharmacies'
        ordering = ['name']
        indexes = [
            models.Index(fields=['facility', 'is_active']),
            models.Index(fields=['license_number']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.city}"


class Prescription(FacilityScopedModel):
    """
    Main prescription record.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Prescription number
    prescription_number = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique prescription identifier"
    )
    
    # Parties involved
    patient = models.ForeignKey(
        'patients.PatientProfile',
        on_delete=models.CASCADE,
        related_name='prescriptions'
    )
    prescriber = models.ForeignKey(
        'accounts.User',
        on_delete=models.PROTECT,
        related_name='prescriptions_written',
        help_text="Provider who wrote the prescription"
    )
    pharmacy = models.ForeignKey(
        Pharmacy,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prescriptions'
    )
    
    # Related encounter/appointment
    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prescriptions'
    )
    
    # Prescription details
    prescribed_date = models.DateTimeField(
        default=timezone.now,
        help_text="When prescription was written"
    )
    
    # Diagnosis/indication
    diagnosis = models.TextField(
        blank=True,
        help_text="Diagnosis or indication for prescription"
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
            ('draft', 'Draft'),
            ('active', 'Active'),
            ('sent', 'Sent to Pharmacy'),
            ('in_progress', 'In Progress at Pharmacy'),
            ('ready', 'Ready for Pickup'),
            ('dispensed', 'Dispensed'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
            ('discontinued', 'Discontinued'),
        ],
        default='draft'
    )
    
    # E-prescribing
    is_electronic = models.BooleanField(
        default=True,
        help_text="Sent electronically vs paper"
    )
    sent_to_pharmacy_at = models.DateTimeField(null=True, blank=True)
    pharmacy_acknowledged_at = models.DateTimeField(null=True, blank=True)
    
    # Dispensing
    dispensed_at = models.DateTimeField(null=True, blank=True)
    dispensed_by = models.CharField(
        max_length=255,
        blank=True,
        help_text="Pharmacist who dispensed"
    )
    
    # Refills
    refills_allowed = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(12)],
        help_text="Number of refills allowed"
    )
    refills_remaining = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Number of refills remaining"
    )
    
    # Validity
    valid_until = models.DateField(
        null=True,
        blank=True,
        help_text="Prescription expiration date"
    )
    
    # Special instructions
    pharmacy_notes = models.TextField(
        blank=True,
        help_text="Notes for pharmacist"
    )
    patient_instructions = models.TextField(
        blank=True,
        help_text="Instructions for patient"
    )
    
    # Substitution
    substitution_allowed = models.BooleanField(
        default=True,
        help_text="Generic substitution allowed"
    )
    
    # Digital signature
    electronic_signature = models.TextField(
        blank=True,
        help_text="Prescriber's electronic signature"
    )
    signature_timestamp = models.DateTimeField(null=True, blank=True)
    
    # Insurance
    prior_authorization_required = models.BooleanField(default=False)
    prior_authorization_number = models.CharField(max_length=100, blank=True)
    
    class Meta:
        db_table = 'prescriptions_prescription'
        verbose_name = 'Prescription'
        verbose_name_plural = 'Prescriptions'
        ordering = ['-prescribed_date']
        indexes = [
            models.Index(fields=['patient', 'prescribed_date']),
            models.Index(fields=['prescriber', 'prescribed_date']),
            models.Index(fields=['facility', 'status']),
            models.Index(fields=['prescription_number']),
            models.Index(fields=['status', 'prescribed_date']),
        ]
    
    def __str__(self):
        return f"Rx {self.prescription_number} - {self.patient.user.get_full_name()}"
    
    def send_to_pharmacy(self):
        """Mark prescription as sent to pharmacy."""
        if self.pharmacy and self.is_electronic:
            self.status = 'sent'
            self.sent_to_pharmacy_at = timezone.now()
            self.save(update_fields=['status', 'sent_to_pharmacy_at'])
            
            # Send notification to patient
            from apps.notifications.services import NotificationService
            NotificationService.create_notification(
                recipient=self.patient.user,
                channel='push',
                message=f"Your prescription has been sent to {self.pharmacy.name}",
                subject="Prescription Sent",
                priority='normal',
                category='clinical',
                entity_type='prescription',
                entity_id=self.id,
                send_immediately=True
            )
    
    def mark_dispensed(self):
        """Mark prescription as dispensed."""
        self.status = 'dispensed'
        self.dispensed_at = timezone.now()
        self.refills_remaining = self.refills_allowed
        self.save(update_fields=['status', 'dispensed_at', 'refills_remaining'])


class PrescriptionItem(BaseModel):
    """
    Individual medication on a prescription.
    One prescription can have multiple medications.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name='items'
    )
    medication = models.ForeignKey(
        Medication,
        on_delete=models.PROTECT,
        related_name='prescription_items'
    )
    
    # Medication details
    medication_name = models.CharField(
        max_length=255,
        help_text="Medication name as written (may differ from master)"
    )
    dosage_form = models.CharField(
        max_length=100,
        help_text="e.g., tablet, capsule, liquid"
    )
    strength = models.CharField(
        max_length=100,
        help_text="e.g., 500mg, 10mg/mL"
    )
    route = models.CharField(
        max_length=50,
        help_text="Route of administration (oral, IV, etc.)"
    )
    
    # Dosing instructions (SIG)
    dosage_instruction = models.TextField(
        help_text="Complete dosing instructions (SIG)"
    )
    dose = models.CharField(
        max_length=100,
        help_text="e.g., '2 tablets', '10 mL'"
    )
    frequency = models.CharField(
        max_length=100,
        help_text="e.g., 'twice daily', 'every 6 hours'"
    )
    duration = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., '7 days', '2 weeks', 'as needed'"
    )
    
    # Quantity
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Total quantity to dispense"
    )
    quantity_unit = models.CharField(
        max_length=50,
        default='tablets',
        help_text="Unit of quantity (tablets, mL, etc.)"
    )
    
    # Days supply
    days_supply = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text="Number of days medication should last"
    )
    
    # PRN (as needed)
    is_prn = models.BooleanField(
        default=False,
        help_text="Take as needed (PRN)"
    )
    prn_reason = models.CharField(
        max_length=255,
        blank=True,
        help_text="Reason for PRN use (e.g., 'for pain', 'for fever')"
    )
    
    # Special instructions
    additional_instructions = models.TextField(
        blank=True,
        help_text="Additional patient instructions"
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    discontinuation_reason = models.TextField(blank=True)
    discontinued_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'prescriptions_prescription_item'
        verbose_name = 'Prescription Item'
        verbose_name_plural = 'Prescription Items'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.medication_name} {self.strength} - {self.dosage_instruction}"


class PrescriptionRefill(BaseModel):
    """
    Refill request and tracking.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name='refills'
    )
    
    # Request details
    requested_at = models.DateTimeField(default=timezone.now)
    requested_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='refill_requests'
    )
    request_method = models.CharField(
        max_length=50,
        choices=[
            ('phone', 'Phone'),
            ('online', 'Online Portal'),
            ('in_person', 'In Person'),
            ('auto', 'Automatic'),
        ],
        default='online'
    )
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('denied', 'Denied'),
            ('ready', 'Ready for Pickup'),
            ('dispensed', 'Dispensed'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    
    # Approval
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='refills_reviewed'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    denial_reason = models.TextField(blank=True)
    
    # Dispensing
    dispensed_at = models.DateTimeField(null=True, blank=True)
    dispensed_by = models.CharField(max_length=255, blank=True)
    
    # Notes
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'prescriptions_refill'
        verbose_name = 'Prescription Refill'
        verbose_name_plural = 'Prescription Refills'
        ordering = ['-requested_at']
        indexes = [
            models.Index(fields=['prescription', 'status']),
            models.Index(fields=['status', 'requested_at']),
        ]
    
    def __str__(self):
        return f"Refill for {self.prescription.prescription_number} - {self.status}"
    
    def approve(self, reviewer):
        """Approve refill request."""
        if self.prescription.refills_remaining > 0:
            self.status = 'approved'
            self.reviewed_by = reviewer
            self.reviewed_at = timezone.now()
            self.save()
            
            # Decrement refills
            self.prescription.refills_remaining -= 1
            self.prescription.save(update_fields=['refills_remaining'])
            
            # Notify patient
            from apps.notifications.services import NotificationService
            NotificationService.create_notification(
                recipient=self.prescription.patient.user,
                channel='push',
                message=f"Your refill request has been approved and is being prepared",
                subject="Refill Approved",
                priority='normal',
                category='clinical',
                entity_type='prescription_refill',
                entity_id=self.id,
                send_immediately=True
            )
            return True
        return False
    
    def deny(self, reviewer, reason):
        """Deny refill request."""
        self.status = 'denied'
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.denial_reason = reason
        self.save()
        
        # Notify patient
        from apps.notifications.services import NotificationService
        NotificationService.create_notification(
            recipient=self.prescription.patient.user,
            channel='push',
            message=f"Your refill request was denied. Please contact your provider.",
            subject="Refill Denied",
            priority='high',
            category='clinical',
            entity_type='prescription_refill',
            entity_id=self.id,
            send_immediately=True
        )


class MedicationAllergy(BaseModel):
    """
    Patient's medication allergies and adverse reactions.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    patient = models.ForeignKey(
        'patients.PatientProfile',
        on_delete=models.CASCADE,
        related_name='medication_allergies'
    )
    medication = models.ForeignKey(
        Medication,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='allergies'
    )
    
    # Allergen details
    allergen_name = models.CharField(
        max_length=255,
        help_text="Medication or substance name"
    )
    allergen_type = models.CharField(
        max_length=50,
        choices=[
            ('medication', 'Medication'),
            ('drug_class', 'Drug Class'),
            ('ingredient', 'Ingredient'),
        ],
        default='medication'
    )
    
    # Reaction
    severity = models.CharField(
        max_length=50,
        choices=[
            ('mild', 'Mild'),
            ('moderate', 'Moderate'),
            ('severe', 'Severe'),
            ('life_threatening', 'Life-Threatening'),
        ],
        default='moderate'
    )
    reaction_type = models.CharField(
        max_length=50,
        choices=[
            ('allergy', 'True Allergy'),
            ('intolerance', 'Intolerance'),
            ('adverse_reaction', 'Adverse Reaction'),
            ('contraindication', 'Contraindication'),
        ],
        default='allergy'
    )
    
    # Symptoms
    symptoms = models.TextField(
        help_text="Description of allergic reaction/symptoms"
    )
    onset_date = models.DateField(
        null=True,
        blank=True,
        help_text="When allergy was first noted"
    )
    
    # Documentation
    documented_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='documented_allergies'
    )
    verified = models.BooleanField(
        default=False,
        help_text="Allergy verified by healthcare provider"
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    resolution_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'prescriptions_medication_allergy'
        verbose_name = 'Medication Allergy'
        verbose_name_plural = 'Medication Allergies'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['patient', 'is_active']),
            models.Index(fields=['severity']),
        ]
    
    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.allergen_name} ({self.severity})"
