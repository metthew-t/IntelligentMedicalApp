"""
Django admin configuration for patients app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    PatientProfile, Allergy, MedicalHistory, FamilyMember,
    PatientDocument, PortalActivity
)


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    """Admin interface for PatientProfile model."""
    list_display = [
        'medical_record_number', 'full_name_display', 'date_of_birth',
        'age_display', 'gender', 'phone_primary', 'portal_access',
        'facility', 'is_active'
    ]
    list_filter = [
        'gender', 'blood_type', 'portal_access_enabled', 'facility',
        'is_active', 'created_at'
    ]
    search_fields = [
        'medical_record_number', 'national_id', 'user__first_name',
        'user__last_name', 'user__email', 'phone_primary'
    ]
    readonly_fields = ['created_at', 'updated_at', 'portal_last_access', 'portal_activation_date']
    autocomplete_fields = ['user', 'facility']
    
    fieldsets = (
        ('Patient Information', {
            'fields': ('user', 'medical_record_number', 'national_id', 'facility', 'photo')
        }),
        ('Demographics', {
            'fields': (
                'date_of_birth', 'gender', 'blood_type', 'marital_status'
            )
        }),
        ('Contact Information', {
            'fields': (
                'phone_primary', 'phone_secondary', 'email',
                'region', 'zone', 'woreda', 'kebele', 'house_number'
            )
        }),
        ('Emergency Contact', {
            'fields': (
                'emergency_contact_name', 'emergency_contact_relationship',
                'emergency_contact_phone'
            )
        }),
        ('Insurance', {
            'fields': ('insurance_provider', 'insurance_number', 'insurance_expiry_date')
        }),
        ('Portal Access', {
            'fields': (
                'portal_access_enabled', 'portal_activation_date', 'portal_last_access',
                'preferred_language', 'communication_preference'
            )
        }),
        ('System', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )
    
    def full_name_display(self, obj):
        """Display patient full name."""
        return obj.user.get_full_name()
    full_name_display.short_description = 'Name'
    
    def age_display(self, obj):
        """Display patient age."""
        return f"{obj.get_age()} years"
    age_display.short_description = 'Age'
    
    def portal_access(self, obj):
        """Display portal access status."""
        if obj.portal_access_enabled:
            if obj.portal_last_access:
                return format_html(
                    '<span style="color: green;">✓ Active (Last: {})</span>',
                    obj.portal_last_access.strftime('%Y-%m-%d')
                )
            return format_html('<span style="color: orange;">⚠ Enabled (Never used)</span>')
        return format_html('<span style="color: red;">✗ Disabled</span>')
    portal_access.short_description = 'Portal'


@admin.register(Allergy)
class AllergyAdmin(admin.ModelAdmin):
    """Admin interface for Allergy model."""
    list_display = [
        'patient_display', 'allergen', 'allergen_type', 'severity_display',
        'verified_status', 'is_active'
    ]
    list_filter = ['allergen_type', 'severity', 'is_active', 'created_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'allergen']
    readonly_fields = ['created_at', 'updated_at', 'verified_at']
    autocomplete_fields = ['patient', 'verified_by']
    
    fieldsets = (
        ('Allergy Information', {
            'fields': ('patient', 'allergen', 'allergen_type', 'severity')
        }),
        ('Details', {
            'fields': ('reaction', 'onset_date')
        }),
        ('Verification', {
            'fields': ('verified_by', 'verified_at')
        }),
        ('System', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )
    
    def patient_display(self, obj):
        return obj.patient.user.get_full_name()
    patient_display.short_description = 'Patient'
    
    def severity_display(self, obj):
        """Display severity with color coding."""
        colors = {
            'mild': 'green',
            'moderate': 'orange',
            'severe': 'red',
            'life_threatening': 'darkred'
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colors.get(obj.severity, 'black'),
            obj.get_severity_display()
        )
    severity_display.short_description = 'Severity'
    
    def verified_status(self, obj):
        """Display verification status."""
        if obj.verified_by and obj.verified_at:
            return format_html(
                '<span style="color: green;">✓ Verified</span>'
            )
        return format_html('<span style="color: orange;">⚠ Unverified</span>')
    verified_status.short_description = 'Verified'


@admin.register(MedicalHistory)
class MedicalHistoryAdmin(admin.ModelAdmin):
    """Admin interface for MedicalHistory model."""
    list_display = [
        'patient_display', 'condition', 'icd_code', 'diagnosis_date',
        'status', 'diagnosed_by', 'is_active'
    ]
    list_filter = ['status', 'is_active', 'diagnosis_date']
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'condition', 'icd_code'
    ]
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['patient', 'diagnosed_by']
    date_hierarchy = 'diagnosis_date'
    
    def patient_display(self, obj):
        return obj.patient.user.get_full_name()
    patient_display.short_description = 'Patient'


@admin.register(FamilyMember)
class FamilyMemberAdmin(admin.ModelAdmin):
    """Admin interface for FamilyMember model."""
    list_display = [
        'patient_display', 'family_member_display', 'relationship',
        'access_status', 'expires_at', 'is_active'
    ]
    list_filter = [
        'relationship', 'authorized_by_patient', 'is_active', 'created_at'
    ]
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'user__first_name', 'user__last_name', 'user__email'
    ]
    readonly_fields = ['created_at', 'updated_at', 'authorized_date']
    autocomplete_fields = ['patient', 'user']
    
    fieldsets = (
        ('Family Member', {
            'fields': ('patient', 'user', 'relationship')
        }),
        ('Permissions', {
            'fields': (
                'can_view_medical_records', 'can_schedule_appointments',
                'can_view_billing', 'can_communicate_providers'
            )
        }),
        ('Authorization', {
            'fields': (
                'authorized_by_patient', 'authorized_date', 'expires_at'
            )
        }),
        ('System', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )
    
    def patient_display(self, obj):
        return obj.patient.user.get_full_name()
    patient_display.short_description = 'Patient'
    
    def family_member_display(self, obj):
        return obj.user.get_full_name()
    family_member_display.short_description = 'Family Member'
    
    def access_status(self, obj):
        """Display access status."""
        if obj.is_access_valid():
            return format_html('<span style="color: green;">✓ Valid</span>')
        elif not obj.authorized_by_patient:
            return format_html('<span style="color: orange;">⚠ Not Authorized</span>')
        elif not obj.is_active:
            return format_html('<span style="color: red;">✗ Inactive</span>')
        else:
            return format_html('<span style="color: red;">✗ Expired</span>')
    access_status.short_description = 'Access'


@admin.register(PatientDocument)
class PatientDocumentAdmin(admin.ModelAdmin):
    """Admin interface for PatientDocument model."""
    list_display = [
        'title', 'patient_display', 'document_type', 'document_date',
        'file_size_display', 'visible_to_patient', 'facility', 'is_active'
    ]
    list_filter = [
        'document_type', 'visible_to_patient', 'facility',
        'is_active', 'document_date'
    ]
    search_fields = [
        'title', 'description', 'patient__user__first_name',
        'patient__user__last_name'
    ]
    readonly_fields = ['created_at', 'updated_at', 'file_size', 'mime_type']
    autocomplete_fields = ['patient', 'uploaded_by', 'facility']
    date_hierarchy = 'document_date'
    
    def patient_display(self, obj):
        return obj.patient.user.get_full_name()
    patient_display.short_description = 'Patient'
    
    def file_size_display(self, obj):
        """Display file size in human-readable format."""
        size = obj.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    file_size_display.short_description = 'File Size'


@admin.register(PortalActivity)
class PortalActivityAdmin(admin.ModelAdmin):
    """Admin interface for PortalActivity model."""
    list_display = [
        'patient_display', 'user_display', 'activity_type',
        'timestamp', 'ip_address'
    ]
    list_filter = ['activity_type', 'timestamp']
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'user__first_name', 'user__last_name', 'ip_address'
    ]
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    def patient_display(self, obj):
        return obj.patient.user.get_full_name()
    patient_display.short_description = 'Patient'
    
    def user_display(self, obj):
        return obj.user.get_full_name()
    user_display.short_description = 'User'
    
    def has_add_permission(self, request):
        """Disable manual creation."""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Disable editing."""
        return False
