"""
Admin configuration for prescriptions app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Medication,
    Pharmacy,
    Prescription,
    PrescriptionItem,
    PrescriptionRefill,
    MedicationAllergy
)


@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    """Admin for medications."""
    
    list_display = [
        'name', 'generic_name', 'category', 'controlled_badge',
        'high_risk_badge', 'is_active', 'created_at'
    ]
    list_filter = [
        'category', 'is_controlled', 'is_high_risk',
        'requires_monitoring', 'is_active', 'is_otc'
    ]
    search_fields = ['name', 'generic_name', 'drug_class', 'rxcui', 'ndc']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'generic_name', 'brand_names', 'drug_class', 'category')
        }),
        ('Identification Codes', {
            'fields': ('rxcui', 'ndc', 'atc_code')
        }),
        ('Forms and Administration', {
            'fields': ('dosage_forms', 'strengths', 'routes')
        }),
        ('Controlled Substance', {
            'fields': ('is_controlled', 'schedule')
        }),
        ('Safety', {
            'fields': ('is_high_risk', 'requires_monitoring')
        }),
        ('Clinical Information', {
            'fields': ('indications', 'contraindications', 'side_effects', 'warnings')
        }),
        ('Interactions', {
            'fields': ('drug_interactions', 'food_interactions')
        }),
        ('Availability', {
            'fields': ('is_active', 'is_otc')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def controlled_badge(self, obj):
        """Display controlled substance badge."""
        if obj.is_controlled:
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 3px 10px; '
                'border-radius: 3px; font-weight: bold;">Schedule {}</span>',
                obj.schedule
            )
        return format_html('<span style="color: #6c757d;">—</span>')
    controlled_badge.short_description = 'Controlled'
    
    def high_risk_badge(self, obj):
        """Display high risk badge."""
        if obj.is_high_risk:
            return format_html(
                '<span style="background-color: #ffc107; color: black; padding: 3px 10px; '
                'border-radius: 3px; font-weight: bold;">HIGH RISK</span>'
            )
        return format_html('<span style="color: #6c757d;">—</span>')
    high_risk_badge.short_description = 'Risk'


@admin.register(Pharmacy)
class PharmacyAdmin(admin.ModelAdmin):
    """Admin for pharmacies."""
    
    list_display = [
        'name', 'city', 'license_number', 'phone',
        'accepts_e_prescriptions', 'is_preferred', 'is_active'
    ]
    list_filter = [
        'facility', 'network_type', 'is_active',
        'is_preferred', 'accepts_e_prescriptions', 'offers_delivery'
    ]
    search_fields = ['name', 'city', 'license_number', 'phone']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('facility', 'name', 'license_number', 'network_type')
        }),
        ('Address', {
            'fields': ('address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country')
        }),
        ('Contact', {
            'fields': ('phone', 'fax', 'email', 'website')
        }),
        ('Services', {
            'fields': ('hours_of_operation', 'is_24_hour', 'accepts_e_prescriptions', 'offers_delivery')
        }),
        ('Integration', {
            'fields': ('ncpdp_id', 'npi')
        }),
        ('Status', {
            'fields': ('is_active', 'is_preferred')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


class PrescriptionItemInline(admin.TabularInline):
    """Inline for prescription items."""
    model = PrescriptionItem
    extra = 1
    fields = [
        'medication', 'medication_name', 'strength', 'dosage_form',
        'dose', 'frequency', 'duration', 'quantity', 'is_active'
    ]
    readonly_fields = ['created_at']


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    """Admin for prescriptions."""
    
    list_display = [
        'prescription_number', 'patient_name', 'prescriber_name',
        'prescribed_date', 'status_badge', 'refills_display', 'is_electronic'
    ]
    list_filter = [
        'facility', 'status', 'is_electronic',
        'prescribed_date', 'prior_authorization_required'
    ]
    search_fields = [
        'prescription_number', 'patient__user__first_name',
        'patient__user__last_name', 'prescriber__first_name', 'prescriber__last_name'
    ]
    readonly_fields = ['created_at', 'updated_at', 'sent_to_pharmacy_at', 'pharmacy_acknowledged_at']
    inlines = [PrescriptionItemInline]
    date_hierarchy = 'prescribed_date'
    
    fieldsets = (
        ('Identification', {
            'fields': ('prescription_number', 'facility')
        }),
        ('Parties', {
            'fields': ('patient', 'prescriber', 'pharmacy', 'appointment')
        }),
        ('Clinical', {
            'fields': ('prescribed_date', 'diagnosis', 'diagnosis_codes')
        }),
        ('Status', {
            'fields': ('status', 'is_electronic', 'sent_to_pharmacy_at', 'pharmacy_acknowledged_at')
        }),
        ('Dispensing', {
            'fields': ('dispensed_at', 'dispensed_by')
        }),
        ('Refills', {
            'fields': ('refills_allowed', 'refills_remaining', 'valid_until')
        }),
        ('Instructions', {
            'fields': ('pharmacy_notes', 'patient_instructions', 'substitution_allowed')
        }),
        ('Signature', {
            'fields': ('electronic_signature', 'signature_timestamp')
        }),
        ('Authorization', {
            'fields': ('prior_authorization_required', 'prior_authorization_number')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def patient_name(self, obj):
        """Return patient name."""
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Patient'
    patient_name.admin_order_field = 'patient__user__last_name'
    
    def prescriber_name(self, obj):
        """Return prescriber name."""
        return obj.prescriber.get_full_name()
    prescriber_name.short_description = 'Prescriber'
    prescriber_name.admin_order_field = 'prescriber__last_name'
    
    def status_badge(self, obj):
        """Display colored status badge."""
        colors = {
            'draft': '#6c757d',
            'active': '#28a745',
            'sent': '#17a2b8',
            'in_progress': '#ffc107',
            'ready': '#20c997',
            'dispensed': '#007bff',
            'completed': '#6c757d',
            'cancelled': '#dc3545',
            'discontinued': '#dc3545',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    status_badge.admin_order_field = 'status'
    
    def refills_display(self, obj):
        """Display refills information."""
        return f"{obj.refills_remaining}/{obj.refills_allowed}"
    refills_display.short_description = 'Refills (Rem/Total)'


@admin.register(PrescriptionItem)
class PrescriptionItemAdmin(admin.ModelAdmin):
    """Admin for prescription items."""
    
    list_display = [
        'prescription', 'medication_name', 'strength',
        'dose', 'frequency', 'quantity', 'is_active'
    ]
    list_filter = ['is_active', 'is_prn', 'dosage_form', 'route']
    search_fields = [
        'medication_name', 'prescription__prescription_number',
        'medication__name'
    ]
    readonly_fields = ['created_at', 'updated_at', 'discontinued_at']
    
    fieldsets = (
        ('Prescription', {
            'fields': ('prescription', 'medication')
        }),
        ('Medication Details', {
            'fields': ('medication_name', 'dosage_form', 'strength', 'route')
        }),
        ('Dosing', {
            'fields': (
                'dosage_instruction', 'dose', 'frequency', 'duration',
                'quantity', 'quantity_unit', 'days_supply'
            )
        }),
        ('PRN', {
            'fields': ('is_prn', 'prn_reason')
        }),
        ('Instructions', {
            'fields': ('additional_instructions',)
        }),
        ('Status', {
            'fields': ('is_active', 'discontinuation_reason', 'discontinued_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(PrescriptionRefill)
class PrescriptionRefillAdmin(admin.ModelAdmin):
    """Admin for prescription refills."""
    
    list_display = [
        'prescription', 'requested_at', 'status_badge',
        'requested_by', 'reviewed_by', 'reviewed_at'
    ]
    list_filter = ['status', 'request_method', 'requested_at']
    search_fields = [
        'prescription__prescription_number',
        'requested_by__first_name', 'requested_by__last_name'
    ]
    readonly_fields = ['created_at', 'updated_at', 'requested_at', 'reviewed_at', 'dispensed_at']
    date_hierarchy = 'requested_at'
    
    fieldsets = (
        ('Prescription', {
            'fields': ('prescription',)
        }),
        ('Request', {
            'fields': ('requested_at', 'requested_by', 'request_method')
        }),
        ('Review', {
            'fields': ('status', 'reviewed_by', 'reviewed_at', 'denial_reason')
        }),
        ('Dispensing', {
            'fields': ('dispensed_at', 'dispensed_by')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def status_badge(self, obj):
        """Display colored status badge."""
        colors = {
            'pending': '#ffc107',
            'approved': '#28a745',
            'denied': '#dc3545',
            'ready': '#17a2b8',
            'dispensed': '#007bff',
            'cancelled': '#6c757d',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    status_badge.admin_order_field = 'status'


@admin.register(MedicationAllergy)
class MedicationAllergyAdmin(admin.ModelAdmin):
    """Admin for medication allergies."""
    
    list_display = [
        'patient_name', 'allergen_name', 'severity_badge',
        'reaction_type', 'verified', 'is_active'
    ]
    list_filter = [
        'severity', 'reaction_type', 'allergen_type',
        'verified', 'is_active', 'onset_date'
    ]
    search_fields = [
        'allergen_name', 'patient__user__first_name',
        'patient__user__last_name', 'symptoms'
    ]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Patient', {
            'fields': ('patient',)
        }),
        ('Allergen', {
            'fields': ('medication', 'allergen_name', 'allergen_type')
        }),
        ('Reaction', {
            'fields': ('severity', 'reaction_type', 'symptoms', 'onset_date')
        }),
        ('Documentation', {
            'fields': ('documented_by', 'verified')
        }),
        ('Status', {
            'fields': ('is_active', 'resolution_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def patient_name(self, obj):
        """Return patient name."""
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Patient'
    patient_name.admin_order_field = 'patient__user__last_name'
    
    def severity_badge(self, obj):
        """Display colored severity badge."""
        colors = {
            'mild': '#28a745',
            'moderate': '#ffc107',
            'severe': '#fd7e14',
            'life_threatening': '#dc3545',
        }
        color = colors.get(obj.severity, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color, obj.get_severity_display().upper()
        )
    severity_badge.short_description = 'Severity'
    severity_badge.admin_order_field = 'severity'
