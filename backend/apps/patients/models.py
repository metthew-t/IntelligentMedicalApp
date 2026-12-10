"""
Patient models for the Intelligent Medical System.
Includes patient profiles, medical records, and patient portal features.
"""
import uuid
from django.db import models
from django.core.validators import RegexValidator
from apps.core.models import BaseModel, FacilityScopedModel


class PatientProfile(FacilityScopedModel):
    """
    Patient demographic and profile information.
    Extends User model for patients.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='patient_profile',
        help_text="Linked user account for portal access"
    )
    
    # Identification
    medical_record_number = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique patient identifier (MRN)"
    )
    national_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="National ID card number"
    )
    
    # Demographics
    date_of_birth = models.DateField(help_text="Patient date of birth")
    gender = models.CharField(
        max_length=20,
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
            ('unknown', 'Unknown/Not Disclosed'),
        ],
        default='unknown'
    )
    blood_type = models.CharField(
        max_length=10,
        choices=[
            ('A+', 'A+'), ('A-', 'A-'),
            ('B+', 'B+'), ('B-', 'B-'),
            ('AB+', 'AB+'), ('AB-', 'AB-'),
            ('O+', 'O+'), ('O-', 'O-'),
            ('unknown', 'Unknown'),
        ],
        default='unknown',
        blank=True
    )
    marital_status = models.CharField(
        max_length=20,
        choices=[
            ('single', 'Single'),
            ('married', 'Married'),
            ('divorced', 'Divorced'),
            ('widowed', 'Widowed'),
            ('other', 'Other'),
        ],
        blank=True
    )
    
    # Contact Information
    phone_primary = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number format: '+251911234567'"
            )
        ],
        help_text="Primary contact number"
    )
    phone_secondary = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    
    # Address (Ethiopian structure)
    region = models.CharField(max_length=100, blank=True)
    zone = models.CharField(max_length=100, blank=True)
    woreda = models.CharField(max_length=100, blank=True)
    kebele = models.CharField(max_length=100, blank=True)
    house_number = models.CharField(max_length=50, blank=True)
    
    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=255, blank=True)
    emergency_contact_relationship = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    
    # Insurance
    insurance_provider = models.CharField(max_length=255, blank=True)
    insurance_number = models.CharField(max_length=100, blank=True)
    insurance_expiry_date = models.DateField(null=True, blank=True)
    
    # Portal Access
    portal_access_enabled = models.BooleanField(
        default=True,
        help_text="Patient can access portal"
    )
    portal_activation_date = models.DateTimeField(null=True, blank=True)
    portal_last_access = models.DateTimeField(null=True, blank=True)
    
    # Preferences
    preferred_language = models.CharField(
        max_length=10,
        choices=[
            ('en', 'English'),
            ('am', 'Amharic'),
            ('om', 'Afaan Oromo'),
            ('ti', 'Tigrinya'),
        ],
        default='en'
    )
    communication_preference = models.CharField(
        max_length=20,
        choices=[
            ('email', 'Email'),
            ('sms', 'SMS'),
            ('phone', 'Phone Call'),
            ('portal', 'Portal Message'),
        ],
        default='sms'
    )
    
    # Photo
    photo = models.ImageField(
        upload_to='patient_photos/',
        null=True,
        blank=True,
        help_text="Patient photo"
    )
    
    class Meta:
        db_table = 'patients_patient_profile'
        verbose_name = 'Patient Profile'
        verbose_name_plural = 'Patient Profiles'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['medical_record_number']),
            models.Index(fields=['national_id']),
            models.Index(fields=['facility', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.medical_record_number}"
    
    def get_age(self):
        """Calculate patient age."""
        from datetime import date
        today = date.today()
        age = today.year - self.date_of_birth.year
        if today.month < self.date_of_birth.month or \
           (today.month == self.date_of_birth.month and today.day < self.date_of_birth.day):
            age -= 1
        return age
    
    def update_portal_access(self):
        """Update last portal access timestamp."""
        from django.utils import timezone
        self.portal_last_access = timezone.now()
        self.save(update_fields=['portal_last_access'])


class Allergy(BaseModel):
    """
    Patient allergy information.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE,
        related_name='allergies'
    )
    
    allergen = models.CharField(max_length=255, help_text="Allergen name")
    allergen_type = models.CharField(
        max_length=50,
        choices=[
            ('medication', 'Medication'),
            ('food', 'Food'),
            ('environmental', 'Environmental'),
            ('other', 'Other'),
        ]
    )
    severity = models.CharField(
        max_length=20,
        choices=[
            ('mild', 'Mild'),
            ('moderate', 'Moderate'),
            ('severe', 'Severe'),
            ('life_threatening', 'Life-Threatening'),
        ]
    )
    reaction = models.TextField(help_text="Description of allergic reaction")
    onset_date = models.DateField(null=True, blank=True)
    
    verified_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='verified_allergies'
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'patients_allergy'
        verbose_name = 'Allergy'
        verbose_name_plural = 'Allergies'
        ordering = ['-severity', 'allergen']
    
    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.allergen} ({self.severity})"


class MedicalHistory(BaseModel):
    """
    Patient medical history.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE,
        related_name='medical_history'
    )
    
    condition = models.CharField(max_length=255, help_text="Medical condition/diagnosis")
    icd_code = models.CharField(max_length=20, blank=True, help_text="ICD-10 code")
    diagnosis_date = models.DateField(help_text="Date of diagnosis")
    status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('resolved', 'Resolved'),
            ('chronic', 'Chronic'),
            ('in_remission', 'In Remission'),
        ],
        default='active'
    )
    notes = models.TextField(blank=True)
    
    diagnosed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='diagnosed_conditions'
    )
    
    class Meta:
        db_table = 'patients_medical_history'
        verbose_name = 'Medical History'
        verbose_name_plural = 'Medical Histories'
        ordering = ['-diagnosis_date']
    
    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.condition}"


class FamilyMember(BaseModel):
    """
    Family member accounts linked to patient portal.
    Allows family members to manage patient's care.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE,
        related_name='family_members'
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='family_patient_access',
        help_text="Family member user account"
    )
    
    relationship = models.CharField(
        max_length=50,
        choices=[
            ('parent', 'Parent'),
            ('child', 'Child'),
            ('spouse', 'Spouse'),
            ('sibling', 'Sibling'),
            ('guardian', 'Legal Guardian'),
            ('caregiver', 'Caregiver'),
            ('other', 'Other'),
        ]
    )
    
    # Access Permissions
    can_view_medical_records = models.BooleanField(default=True)
    can_schedule_appointments = models.BooleanField(default=True)
    can_view_billing = models.BooleanField(default=True)
    can_communicate_providers = models.BooleanField(default=True)
    
    # Authorization
    authorized_by_patient = models.BooleanField(
        default=False,
        help_text="Patient has authorized this access"
    )
    authorized_date = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Access expiration date"
    )
    
    class Meta:
        db_table = 'patients_family_member'
        verbose_name = 'Family Member'
        verbose_name_plural = 'Family Members'
        unique_together = ['patient', 'user']
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.relationship}) - {self.patient.user.get_full_name()}"
    
    def is_access_valid(self):
        """Check if access is still valid."""
        if not self.is_active or not self.authorized_by_patient:
            return False
        if self.expires_at:
            from django.utils import timezone
            return self.expires_at > timezone.now()
        return True


class PatientDocument(FacilityScopedModel):
    """
    Documents uploaded by or for patients.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    
    title = models.CharField(max_length=255)
    document_type = models.CharField(
        max_length=50,
        choices=[
            ('lab_result', 'Lab Result'),
            ('imaging_report', 'Imaging Report'),
            ('discharge_summary', 'Discharge Summary'),
            ('visit_summary', 'Visit Summary'),
            ('consent_form', 'Consent Form'),
            ('insurance_card', 'Insurance Card'),
            ('id_card', 'ID Card'),
            ('prescription', 'Prescription'),
            ('referral', 'Referral Letter'),
            ('other', 'Other'),
        ]
    )
    
    file = models.FileField(
        upload_to='patient_documents/%Y/%m/',
        help_text="Uploaded document file"
    )
    file_size = models.IntegerField(help_text="File size in bytes")
    mime_type = models.CharField(max_length=100)
    
    description = models.TextField(blank=True)
    document_date = models.DateField(help_text="Date document was created/issued")
    
    uploaded_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_documents'
    )
    
    # Visibility
    visible_to_patient = models.BooleanField(
        default=True,
        help_text="Patient can see this document in portal"
    )
    
    class Meta:
        db_table = 'patients_document'
        verbose_name = 'Patient Document'
        verbose_name_plural = 'Patient Documents'
        ordering = ['-document_date', '-created_at']
    
    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.title}"


class PortalActivity(models.Model):
    """
    Track patient portal activity for analytics and audit.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE,
        related_name='portal_activities'
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        help_text="User who performed the activity"
    )
    
    activity_type = models.CharField(
        max_length=50,
        choices=[
            ('login', 'Login'),
            ('logout', 'Logout'),
            ('view_records', 'Viewed Medical Records'),
            ('view_labs', 'Viewed Lab Results'),
            ('view_imaging', 'Viewed Imaging'),
            ('schedule_appointment', 'Scheduled Appointment'),
            ('cancel_appointment', 'Cancelled Appointment'),
            ('send_message', 'Sent Message'),
            ('download_document', 'Downloaded Document'),
            ('update_profile', 'Updated Profile'),
            ('request_refill', 'Requested Prescription Refill'),
            ('pay_bill', 'Paid Bill'),
        ]
    )
    
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'patients_portal_activity'
        verbose_name = 'Portal Activity'
        verbose_name_plural = 'Portal Activities'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['patient', '-timestamp']),
            models.Index(fields=['activity_type', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.patient.user.get_full_name()} - {self.activity_type} at {self.timestamp}"
