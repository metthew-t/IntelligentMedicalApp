"""
Telemedicine admin configuration.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import (
    VideoConsultation,
    VirtualWaitingRoom,
    ConsultationNote,
    VitalSigns,
    ScreenShare,
    ConsultationPrescription
)


@admin.register(VideoConsultation)
class VideoConsultationAdmin(admin.ModelAdmin):
    """Admin for video consultations."""
    
    list_display = [
        'id', 'patient_link', 'provider_link', 'consultation_type',
        'scheduled_start', 'status_badge', 'platform_badge', 'duration_display'
    ]
    list_filter = ['status', 'consultation_type', 'platform', 'facility', 'is_active']
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'provider__first_name', 'provider__last_name', 'room_id'
    ]
    readonly_fields = [
        'id', 'actual_start_time', 'actual_end_time', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'scheduled_start'
    
    fieldsets = [
        ('Participants', {
            'fields': ['patient', 'provider', 'facility', 'appointment']
        }),
        ('Consultation Details', {
            'fields': [
                'consultation_type', 'chief_complaint', 'scheduled_start',
                'scheduled_duration_minutes'
            ]
        }),
        ('Session Tracking', {
            'fields': [
                'actual_start_time', 'actual_end_time', 'status'
            ]
        }),
        ('Platform', {
            'fields': [
                'platform', 'room_id', 'meeting_url',
                'access_token_patient', 'access_token_provider'
            ]
        }),
        ('Recording', {
            'fields': [
                'is_recorded', 'recording_consent_patient', 'recording_url'
            ]
        }),
        ('Quality & Satisfaction', {
            'fields': [
                'video_quality_rating', 'audio_quality_rating',
                'connection_issues', 'technical_notes',
                'patient_satisfaction_rating', 'patient_feedback'
            ]
        }),
        ('Billing', {
            'fields': ['billed_duration_minutes', 'billing_code']
        }),
        ('Metadata', {
            'fields': ['metadata', 'is_active', 'created_at', 'updated_at']
        }),
    ]
    
    def patient_link(self, obj):
        """Display patient as link."""
        return format_html(
            '<a href="/admin/patients/patientprofile/{}/change/">{}</a>',
            obj.patient.id,
            obj.patient.user.get_full_name()
        )
    patient_link.short_description = 'Patient'
    
    def provider_link(self, obj):
        """Display provider as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.provider.id,
            obj.provider.get_full_name()
        )
    provider_link.short_description = 'Provider'
    
    def status_badge(self, obj):
        """Display status as badge."""
        colors = {
            'scheduled': '#6c757d',
            'waiting': '#17a2b8',
            'ready': '#ffc107',
            'in_progress': '#28a745',
            'completed': '#28a745',
            'cancelled': '#dc3545',
            'no_show': '#dc3545',
            'technical_issue': '#ffc107',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px; font-weight: bold;">{}</span>',
            colors.get(obj.status, '#999'),
            obj.status.upper().replace('_', ' ')
        )
    status_badge.short_description = 'Status'
    
    def platform_badge(self, obj):
        """Display platform as badge."""
        colors = {
            'webrtc': '#007bff',
            'zoom': '#2d8cff',
            'teams': '#6264a7',
            'meet': '#00897b',
            'custom': '#6c757d',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.platform, '#999'),
            obj.platform.upper()
        )
    platform_badge.short_description = 'Platform'
    
    def duration_display(self, obj):
        """Display duration."""
        actual = obj.get_actual_duration_minutes()
        if actual:
            return f"{actual} min (actual)"
        return f"{obj.scheduled_duration_minutes} min (scheduled)"
    duration_display.short_description = 'Duration'
    
    actions = ['mark_completed', 'mark_cancelled']
    
    def mark_completed(self, request, queryset):
        """Bulk mark as completed."""
        for consultation in queryset:
            if not consultation.actual_end_time:
                consultation.actual_end_time = timezone.now()
            consultation.status = 'completed'
            consultation.save()
        self.message_user(request, f'{queryset.count()} consultations marked as completed.')
    mark_completed.short_description = 'Mark selected as completed'
    
    def mark_cancelled(self, request, queryset):
        """Bulk cancel."""
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'{updated} consultations cancelled.')
    mark_cancelled.short_description = 'Cancel selected consultations'


@admin.register(VirtualWaitingRoom)
class VirtualWaitingRoomAdmin(admin.ModelAdmin):
    """Admin for virtual waiting room."""
    
    list_display = [
        'patient_name', 'provider_name', 'patient_joined_at',
        'ready_badge', 'queue_position', 'estimated_wait_minutes'
    ]
    list_filter = ['patient_ready', 'patient_still_waiting']
    search_fields = [
        'consultation__patient__user__first_name',
        'consultation__patient__user__last_name'
    ]
    readonly_fields = ['patient_joined_at', 'provider_notified_at', 'patient_left_at']
    
    def patient_name(self, obj):
        """Get patient name."""
        return obj.consultation.patient.user.get_full_name()
    patient_name.short_description = 'Patient'
    
    def provider_name(self, obj):
        """Get provider name."""
        return obj.consultation.provider.get_full_name()
    provider_name.short_description = 'Provider'
    
    def ready_badge(self, obj):
        """Display ready status."""
        if obj.patient_ready:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 8px; '
                'border-radius: 3px; font-size: 11px;">✓ READY</span>'
            )
        return format_html(
            '<span style="background: #ffc107; color: black; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">⏳ WAITING</span>'
        )
    ready_badge.short_description = 'Status'


@admin.register(ConsultationNote)
class ConsultationNoteAdmin(admin.ModelAdmin):
    """Admin for consultation notes."""
    
    list_display = [
        'id', 'consultation_summary', 'signed_by_link', 'signed_at'
    ]
    list_filter = ['follow_up_required', 'is_active']
    search_fields = [
        'consultation__patient__user__first_name',
        'consultation__patient__user__last_name',
        'subjective', 'assessment'
    ]
    readonly_fields = ['id', 'signed_at', 'created_at', 'updated_at']
    date_hierarchy = 'signed_at'
    
    fieldsets = [
        ('Consultation', {
            'fields': ['consultation']
        }),
        ('SOAP Notes', {
            'fields': ['subjective', 'objective', 'assessment', 'plan']
        }),
        ('Additional History', {
            'fields': [
                'history_of_present_illness', 'review_of_systems',
                'past_medical_history', 'medications_reviewed', 'allergies_reviewed'
            ]
        }),
        ('Diagnosis & Follow-up', {
            'fields': [
                'diagnoses', 'follow_up_required', 'follow_up_timeframe'
            ]
        }),
        ('Signature', {
            'fields': ['signed_by', 'signed_at']
        }),
        ('Metadata', {
            'fields': ['is_active', 'created_at', 'updated_at']
        }),
    ]
    
    def consultation_summary(self, obj):
        """Brief consultation summary."""
        return f"{obj.consultation.patient.user.get_full_name()} - {obj.consultation.scheduled_start.date()}"
    consultation_summary.short_description = 'Consultation'
    
    def signed_by_link(self, obj):
        """Display signed by as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.signed_by.id,
            obj.signed_by.get_full_name()
        )
    signed_by_link.short_description = 'Signed By'


@admin.register(VitalSigns)
class VitalSignsAdmin(admin.ModelAdmin):
    """Admin for vital signs."""
    
    list_display = [
        'consultation_ref', 'recorded_at', 'source_badge',
        'bp_display', 'heart_rate_bpm', 'temp_display', 'spo2_display'
    ]
    list_filter = ['source', 'out_of_normal_range']
    readonly_fields = ['recorded_at', 'bmi']
    date_hierarchy = 'recorded_at'
    
    def consultation_ref(self, obj):
        """Brief consultation reference."""
        return f"{obj.consultation.patient.user.get_full_name()[:20]}..."
    consultation_ref.short_description = 'Consultation'
    
    def source_badge(self, obj):
        """Display source as badge."""
        colors = {
            'self_reported': '#6c757d',
            'home_device': '#17a2b8',
            'wearable': '#28a745',
            'provider_measured': '#007bff',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.source, '#999'),
            obj.get_source_display()
        )
    source_badge.short_description = 'Source'
    
    def bp_display(self, obj):
        """Display blood pressure."""
        if obj.blood_pressure_systolic and obj.blood_pressure_diastolic:
            return f"{obj.blood_pressure_systolic}/{obj.blood_pressure_diastolic}"
        return '-'
    bp_display.short_description = 'BP (mmHg)'
    
    def temp_display(self, obj):
        """Display temperature."""
        if obj.temperature_celsius:
            return f"{obj.temperature_celsius}°C"
        return '-'
    temp_display.short_description = 'Temp'
    
    def spo2_display(self, obj):
        """Display oxygen saturation."""
        if obj.oxygen_saturation:
            return f"{obj.oxygen_saturation}%"
        return '-'
    spo2_display.short_description = 'SpO2'


@admin.register(ScreenShare)
class ScreenShareAdmin(admin.ModelAdmin):
    """Admin for screen shares."""
    
    list_display = [
        'consultation_ref', 'shared_by_link', 'content_type_badge',
        'started_at', 'duration_display'
    ]
    list_filter = ['content_type']
    readonly_fields = ['started_at']
    
    def consultation_ref(self, obj):
        """Brief consultation reference."""
        return f"{obj.consultation.patient.user.get_full_name()[:20]}..."
    consultation_ref.short_description = 'Consultation'
    
    def shared_by_link(self, obj):
        """Display shared by as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.shared_by.id,
            obj.shared_by.get_full_name()
        )
    shared_by_link.short_description = 'Shared By'
    
    def content_type_badge(self, obj):
        """Display content type as badge."""
        return format_html(
            '<span style="background: #007bff; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            obj.get_content_type_display()
        )
    content_type_badge.short_description = 'Content Type'
    
    def duration_display(self, obj):
        """Display duration."""
        if obj.started_at and obj.ended_at:
            duration = obj.ended_at - obj.started_at
            minutes = int(duration.total_seconds() / 60)
            return f"{minutes} min"
        return 'In progress'
    duration_display.short_description = 'Duration'


@admin.register(ConsultationPrescription)
class ConsultationPrescriptionAdmin(admin.ModelAdmin):
    """Admin for consultation prescriptions."""
    
    list_display = [
        'medication_name', 'consultation_ref', 'dosage',
        'sent_badge', 'created_at'
    ]
    list_filter = ['sent_to_pharmacy', 'is_active']
    search_fields = ['medication_name', 'instructions']
    readonly_fields = ['sent_at', 'created_at', 'updated_at']
    
    def consultation_ref(self, obj):
        """Brief consultation reference."""
        return f"{obj.consultation.patient.user.get_full_name()[:20]}..."
    consultation_ref.short_description = 'Consultation'
    
    def sent_badge(self, obj):
        """Display sent status."""
        if obj.sent_to_pharmacy:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 8px; '
                'border-radius: 3px; font-size: 11px;">✓ SENT</span>'
            )
        return format_html(
            '<span style="background: #ffc107; color: black; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">PENDING</span>'
        )
    sent_badge.short_description = 'Status'
