"""
Appointment admin interfaces with AI insights.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    AppointmentType,
    ProviderAvailability,
    Appointment,
    WaitlistEntry,
    SchedulingRule,
    AppointmentReminder
)


@admin.register(AppointmentType)
class AppointmentTypeAdmin(admin.ModelAdmin):
    """
    Admin interface for appointment types.
    """
    list_display = [
        'name', 'code', 'default_duration_minutes', 'total_duration',
        'priority_score', 'can_be_scheduled_online', 'requires_preparation',
        'is_active', 'created_at'
    ]
    list_filter = [
        'is_active', 'can_be_scheduled_online',
        'requires_preparation', 'requires_fasting'
    ]
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'code', 'description', 'is_active')
        }),
        ('Duration Settings', {
            'fields': (
                'default_duration_minutes',
                'buffer_time_before',
                'buffer_time_after'
            )
        }),
        ('Requirements', {
            'fields': (
                'requires_preparation',
                'preparation_instructions',
                'requires_fasting'
            )
        }),
        ('Scheduling', {
            'fields': ('can_be_scheduled_online', 'priority_score')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def total_duration(self, obj):
        """Display total time including buffers."""
        total = (
            obj.default_duration_minutes +
            obj.buffer_time_before +
            obj.buffer_time_after
        )
        return f"{total} min"
    total_duration.short_description = 'Total Duration'


@admin.register(ProviderAvailability)
class ProviderAvailabilityAdmin(admin.ModelAdmin):
    """
    Admin interface for provider availability.
    """
    list_display = [
        'provider', 'facility', 'day_name', 'time_range',
        'effective_period', 'max_appointments_per_slot',
        'no_show_rate_display', 'is_active'
    ]
    list_filter = [
        'is_active', 'day_of_week', 'facility',
        'effective_from', 'effective_until'
    ]
    search_fields = [
        'provider__first_name', 'provider__last_name',
        'facility__name'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    filter_horizontal = ['appointment_types']
    date_hierarchy = 'effective_from'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'provider', 'facility', 'is_active')
        }),
        ('Schedule', {
            'fields': (
                'day_of_week',
                'start_time',
                'end_time',
                'effective_from',
                'effective_until'
            )
        }),
        ('Appointment Settings', {
            'fields': (
                'appointment_types',
                'max_appointments_per_slot'
            )
        }),
        ('AI Optimization Data', {
            'fields': (
                'typical_no_show_rate',
                'average_running_late_minutes'
            ),
            'description': 'Historical data used for AI scheduling optimization'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def day_name(self, obj):
        """Display day name."""
        return obj.get_day_of_week_display()
    day_name.short_description = 'Day'
    day_name.admin_order_field = 'day_of_week'
    
    def time_range(self, obj):
        """Display time range."""
        return f"{obj.start_time.strftime('%H:%M')} - {obj.end_time.strftime('%H:%M')}"
    time_range.short_description = 'Time'
    
    def effective_period(self, obj):
        """Display effective date range."""
        if obj.effective_until:
            return f"{obj.effective_from} to {obj.effective_until}"
        return f"{obj.effective_from} onwards"
    effective_period.short_description = 'Effective Period'
    
    def no_show_rate_display(self, obj):
        """Display no-show rate as percentage."""
        return f"{obj.typical_no_show_rate * 100:.1f}%"
    no_show_rate_display.short_description = 'No-Show Rate'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """
    Admin interface for appointments with AI insights.
    """
    list_display = [
        'appointment_date', 'start_time', 'patient_link',
        'provider', 'appointment_type', 'facility',
        'status_badge', 'no_show_risk_badge',
        'confirmed_badge', 'created_at'
    ]
    list_filter = [
        'status', 'appointment_date', 'facility',
        'appointment_type', 'created_at'
    ]
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'patient__user__phone_number', 'provider__first_name',
        'provider__last_name', 'chief_complaint'
    ]
    readonly_fields = [
        'id', 'no_show_risk_score', 'no_show_risk_factors',
        'reminder_sent_at', 'confirmation_requested_at',
        'confirmed_at', 'checked_in_at', 'cancelled_at',
        'created_at', 'updated_at'
    ]
    date_hierarchy = 'appointment_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'id', 'patient', 'provider', 'appointment_type',
                'facility', 'status'
            )
        }),
        ('Schedule', {
            'fields': (
                'appointment_date',
                'start_time',
                'end_time',
                'actual_start_time',
                'actual_end_time'
            )
        }),
        ('Details', {
            'fields': ('chief_complaint', 'notes')
        }),
        ('AI Predictions', {
            'fields': (
                'no_show_risk_score',
                'no_show_risk_factors'
            ),
            'description': 'AI-powered no-show risk prediction',
            'classes': ('collapse',)
        }),
        ('Reminders & Confirmation', {
            'fields': (
                'reminder_sent_at',
                'confirmation_requested_at',
                'confirmed_at',
                'confirmed_by'
            ),
            'classes': ('collapse',)
        }),
        ('Check-in', {
            'fields': ('checked_in_at',),
            'classes': ('collapse',)
        }),
        ('Cancellation', {
            'fields': (
                'cancelled_at',
                'cancelled_by',
                'cancellation_reason'
            ),
            'classes': ('collapse',)
        }),
        ('Meta', {
            'fields': ('created_by', 'is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def patient_link(self, obj):
        """Display patient as clickable link."""
        url = reverse('admin:patients_patientprofile_change', args=[obj.patient.id])
        return format_html('<a href="{}">{}</a>', url, obj.patient.user.get_full_name())
    patient_link.short_description = 'Patient'
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'scheduled': '#17a2b8',  # info
            'confirmed': '#28a745',  # success
            'checked_in': '#007bff',  # primary
            'in_progress': '#ffc107',  # warning
            'completed': '#28a745',  # success
            'cancelled': '#6c757d',  # secondary
            'no_show': '#dc3545',  # danger
            'rescheduled': '#17a2b8',  # info
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def no_show_risk_badge(self, obj):
        """Display no-show risk as colored badge."""
        risk = obj.no_show_risk_score
        if risk >= 0.7:
            color = '#dc3545'  # High risk - red
            label = 'High'
        elif risk >= 0.4:
            color = '#ffc107'  # Medium risk - yellow
            label = 'Medium'
        else:
            color = '#28a745'  # Low risk - green
            label = 'Low'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;" title="Risk: {:.1%}">{}</span>',
            color,
            risk,
            label
        )
    no_show_risk_badge.short_description = 'No-Show Risk'
    
    def confirmed_badge(self, obj):
        """Display confirmation status."""
        if obj.confirmed_at:
            return format_html(
                '<span style="color: #28a745;">✓ {}</span>',
                obj.confirmed_by or 'Confirmed'
            )
        return format_html('<span style="color: #6c757d;">Not confirmed</span>')
    confirmed_badge.short_description = 'Confirmed'
    
    def get_queryset(self, request):
        """Optimize queryset."""
        return super().get_queryset(request).select_related(
            'patient', 'patient__user', 'provider',
            'appointment_type', 'facility', 'cancelled_by', 'created_by'
        )


@admin.register(WaitlistEntry)
class WaitlistEntryAdmin(admin.ModelAdmin):
    """
    Admin interface for waitlist entries.
    """
    list_display = [
        'patient', 'appointment_type', 'facility',
        'date_range', 'priority_badge', 'urgency_score',
        'status_badge', 'created_at'
    ]
    list_filter = [
        'status', 'priority', 'facility',
        'earliest_acceptable_date', 'created_at'
    ]
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'patient__user__phone_number'
    ]
    readonly_fields = [
        'id', 'urgency_score', 'matched_appointment',
        'matched_at', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'earliest_acceptable_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'id', 'patient', 'facility', 'status', 'is_active'
            )
        }),
        ('Appointment Preferences', {
            'fields': (
                'appointment_type',
                'preferred_provider',
                'earliest_acceptable_date',
                'latest_acceptable_date',
                'preferred_times'
            )
        }),
        ('Priority', {
            'fields': ('priority', 'urgency_score'),
            'description': 'Urgency score is AI-calculated'
        }),
        ('Matching', {
            'fields': ('matched_appointment', 'matched_at'),
            'classes': ('collapse',)
        }),
        ('Notification Preferences', {
            'fields': (
                'notify_via_sms',
                'notify_via_email',
                'notify_via_portal'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def date_range(self, obj):
        """Display acceptable date range."""
        return f"{obj.earliest_acceptable_date} to {obj.latest_acceptable_date}"
    date_range.short_description = 'Date Range'
    
    def priority_badge(self, obj):
        """Display priority as colored badge."""
        colors = {
            'routine': '#28a745',  # green
            'urgent': '#ffc107',  # yellow
            'emergency': '#dc3545',  # red
        }
        color = colors.get(obj.priority, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_priority_display()
        )
    priority_badge.short_description = 'Priority'
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'active': '#17a2b8',  # info
            'matched': '#28a745',  # success
            'expired': '#6c757d',  # secondary
            'cancelled': '#dc3545',  # danger
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'


@admin.register(SchedulingRule)
class SchedulingRuleAdmin(admin.ModelAdmin):
    """
    Admin interface for scheduling rules.
    """
    list_display = [
        'name', 'rule_type_badge', 'priority_order',
        'ml_badge', 'is_active', 'updated_at'
    ]
    list_filter = [
        'is_active', 'rule_type', 'is_ml_optimized',
        'created_at', 'last_ml_update'
    ]
    search_fields = ['name', 'description']
    readonly_fields = [
        'id', 'is_ml_optimized', 'ml_confidence',
        'last_ml_update', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'id', 'name', 'description', 'rule_type',
                'priority_order', 'is_active'
            )
        }),
        ('Rule Configuration', {
            'fields': ('rule_config',),
            'description': 'JSON configuration for the rule logic'
        }),
        ('Machine Learning', {
            'fields': (
                'is_ml_optimized',
                'ml_confidence',
                'last_ml_update'
            ),
            'description': 'ML optimization status and confidence',
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def rule_type_badge(self, obj):
        """Display rule type as badge."""
        return format_html(
            '<span style="background-color: #17a2b8; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            obj.get_rule_type_display()
        )
    rule_type_badge.short_description = 'Type'
    
    def ml_badge(self, obj):
        """Display ML optimization status."""
        if obj.is_ml_optimized:
            return format_html(
                '<span style="color: #28a745;" title="Confidence: {:.1%}">✓ ML Optimized</span>',
                obj.ml_confidence
            )
        return format_html('<span style="color: #6c757d;">Manual</span>')
    ml_badge.short_description = 'ML Status'


@admin.register(AppointmentReminder)
class AppointmentReminderAdmin(admin.ModelAdmin):
    """
    Admin interface for appointment reminders.
    """
    list_display = [
        'appointment', 'reminder_type_badge', 'scheduled_send_time',
        'status_badge', 'actual_sent_time', 'created_at'
    ]
    list_filter = [
        'status', 'reminder_type', 'scheduled_send_time', 'created_at'
    ]
    search_fields = [
        'appointment__patient__user__first_name',
        'appointment__patient__user__last_name',
        'delivery_status'
    ]
    readonly_fields = [
        'id', 'actual_sent_time', 'delivery_status',
        'failure_reason', 'created_at'
    ]
    date_hierarchy = 'scheduled_send_time'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'appointment', 'reminder_type', 'status')
        }),
        ('Timing', {
            'fields': (
                'scheduled_send_time',
                'actual_sent_time'
            )
        }),
        ('Content', {
            'fields': ('message_content',)
        }),
        ('Delivery', {
            'fields': (
                'delivery_status',
                'failure_reason'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def reminder_type_badge(self, obj):
        """Display reminder type as badge."""
        colors = {
            'sms': '#17a2b8',
            'email': '#28a745',
            'portal': '#007bff',
            'phone_call': '#ffc107',
        }
        color = colors.get(obj.reminder_type, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            color,
            obj.get_reminder_type_display()
        )
    reminder_type_badge.short_description = 'Type'
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'pending': '#6c757d',  # secondary
            'sent': '#28a745',  # success
            'failed': '#dc3545',  # danger
            'cancelled': '#6c757d',  # secondary
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def get_queryset(self, request):
        """Optimize queryset."""
        return super().get_queryset(request).select_related(
            'appointment', 'appointment__patient', 'appointment__patient__user'
        )
