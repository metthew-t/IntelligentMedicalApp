"""
Appointment serializers with AI-powered scheduling features.
"""
from rest_framework import serializers
from django.utils import timezone
from django.db import models
from datetime import datetime, timedelta
from .models import (
    AppointmentType,
    ProviderAvailability,
    Appointment,
    WaitlistEntry,
    SchedulingRule,
    AppointmentReminder
)


class AppointmentTypeSerializer(serializers.ModelSerializer):
    """
    Appointment type serializer.
    """
    total_duration_minutes = serializers.SerializerMethodField()
    
    class Meta:
        model = AppointmentType
        fields = [
            'id', 'name', 'code', 'description',
            'default_duration_minutes', 'total_duration_minutes',
            'requires_preparation', 'preparation_instructions',
            'requires_fasting', 'can_be_scheduled_online',
            'buffer_time_before', 'buffer_time_after',
            'priority_score', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_total_duration_minutes(self, obj):
        """Calculate total time including buffers."""
        return (
            obj.default_duration_minutes +
            obj.buffer_time_before +
            obj.buffer_time_after
        )
    
    def validate_code(self, value):
        """Ensure code is uppercase and alphanumeric."""
        if not value.replace('_', '').replace('-', '').isalnum():
            raise serializers.ValidationError(
                "Code must be alphanumeric (underscores and hyphens allowed)"
            )
        return value.upper()


class ProviderAvailabilitySerializer(serializers.ModelSerializer):
    """
    Provider availability serializer.
    """
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    provider_specialization = serializers.CharField(
        source='provider.profile.specialization',
        read_only=True,
        allow_null=True
    )
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    appointment_type_names = serializers.StringRelatedField(
        source='appointment_types',
        many=True,
        read_only=True
    )
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)
    
    class Meta:
        model = ProviderAvailability
        fields = [
            'id', 'provider', 'provider_name', 'provider_specialization',
            'facility', 'facility_name', 'day_of_week', 'day_name',
            'start_time', 'end_time', 'effective_from', 'effective_until',
            'appointment_types', 'appointment_type_names',
            'max_appointments_per_slot', 'typical_no_show_rate',
            'average_running_late_minutes', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Validate availability schedule."""
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        effective_from = data.get('effective_from')
        effective_until = data.get('effective_until')
        
        if start_time and end_time:
            if start_time >= end_time:
                raise serializers.ValidationError({
                    'end_time': 'End time must be after start time'
                })
        
        if effective_from and effective_until:
            if effective_from > effective_until:
                raise serializers.ValidationError({
                    'effective_until': 'End date must be after start date'
                })
        
        return data


class AppointmentListSerializer(serializers.ModelSerializer):
    """
    Appointment list serializer with minimal data.
    """
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    patient_phone = serializers.CharField(source='patient.user.phone_number', read_only=True)
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    appointment_type_name = serializers.CharField(source='appointment_type.name', read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_upcoming = serializers.BooleanField(read_only=True)
    duration_minutes = serializers.IntegerField(source='get_duration_minutes', read_only=True)
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_name', 'patient_phone',
            'provider', 'provider_name', 'appointment_type', 'appointment_type_name',
            'facility', 'facility_name', 'appointment_date', 'start_time', 'end_time',
            'status', 'status_display', 'is_upcoming', 'duration_minutes',
            'no_show_risk_score', 'confirmed_at', 'checked_in_at',
            'created_at', 'updated_at'
        ]


class AppointmentDetailSerializer(serializers.ModelSerializer):
    """
    Detailed appointment serializer with AI predictions.
    """
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    patient_email = serializers.EmailField(source='patient.user.email', read_only=True)
    patient_phone = serializers.CharField(source='patient.user.phone_number', read_only=True)
    patient_date_of_birth = serializers.DateField(source='patient.date_of_birth', read_only=True)
    
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    provider_email = serializers.EmailField(source='provider.email', read_only=True)
    provider_phone = serializers.CharField(source='provider.phone_number', read_only=True)
    
    appointment_type_name = serializers.CharField(source='appointment_type.name', read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    
    cancelled_by_name = serializers.CharField(
        source='cancelled_by.get_full_name',
        read_only=True,
        allow_null=True
    )
    created_by_name = serializers.CharField(
        source='created_by.get_full_name',
        read_only=True,
        allow_null=True
    )
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_upcoming = serializers.BooleanField(read_only=True)
    duration_minutes = serializers.IntegerField(source='get_duration_minutes', read_only=True)
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_name', 'patient_email', 'patient_phone',
            'patient_date_of_birth', 'provider', 'provider_name', 'provider_email',
            'provider_phone', 'appointment_type', 'appointment_type_name',
            'facility', 'facility_name', 'appointment_date', 'start_time', 'end_time',
            'duration_minutes', 'status', 'status_display', 'chief_complaint', 'notes',
            'no_show_risk_score', 'no_show_risk_factors', 'reminder_sent_at',
            'confirmation_requested_at', 'confirmed_at', 'confirmed_by',
            'checked_in_at', 'actual_start_time', 'actual_end_time',
            'cancelled_at', 'cancelled_by', 'cancelled_by_name', 'cancellation_reason',
            'created_by', 'created_by_name', 'is_upcoming', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'no_show_risk_score', 'no_show_risk_factors',
            'reminder_sent_at', 'created_at', 'updated_at'
        ]
    
    def validate(self, data):
        """Validate appointment data."""
        appointment_date = data.get('appointment_date')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        provider = data.get('provider')
        facility = data.get('facility')
        
        # Check if date is not in the past
        if appointment_date and appointment_date < timezone.now().date():
            raise serializers.ValidationError({
                'appointment_date': 'Cannot schedule appointments in the past'
            })
        
        # Validate time range
        if start_time and end_time:
            if start_time >= end_time:
                raise serializers.ValidationError({
                    'end_time': 'End time must be after start time'
                })
        
        # Check provider availability (if updating)
        if appointment_date and start_time and provider:
            day_of_week = appointment_date.weekday()
            availability_exists = ProviderAvailability.objects.filter(
                provider=provider,
                facility=facility,
                day_of_week=day_of_week,
                start_time__lte=start_time,
                end_time__gte=end_time,
                effective_from__lte=appointment_date,
                is_active=True
            ).filter(
                models.Q(effective_until__isnull=True) |
                models.Q(effective_until__gte=appointment_date)
            ).exists()
            
            if not availability_exists:
                raise serializers.ValidationError(
                    'Provider is not available at the selected time'
                )
        
        return data


class AppointmentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating appointments with AI scheduling.
    """
    class Meta:
        model = Appointment
        fields = [
            'patient', 'provider', 'appointment_type', 'facility',
            'appointment_date', 'start_time', 'end_time',
            'chief_complaint', 'notes', 'created_by'
        ]
    
    def validate(self, data):
        """Validate and calculate AI predictions."""
        # Run same validations as detail serializer
        serializer = AppointmentDetailSerializer()
        data = serializer.validate(data)
        
        # TODO: Calculate no-show risk using ML model
        # For now, use simple heuristics
        patient = data.get('patient')
        
        # Check patient's appointment history
        past_no_shows = Appointment.objects.filter(
            patient=patient,
            status='no_show'
        ).count()
        
        total_past_appointments = Appointment.objects.filter(
            patient=patient,
            status__in=['completed', 'no_show']
        ).count()
        
        if total_past_appointments > 0:
            no_show_rate = past_no_shows / total_past_appointments
        else:
            no_show_rate = 0.1  # Default 10% for new patients
        
        data['no_show_risk_score'] = no_show_rate
        data['no_show_risk_factors'] = {
            'past_no_shows': past_no_shows,
            'total_past_appointments': total_past_appointments,
            'calculated_at': timezone.now().isoformat()
        }
        
        return data


class WaitlistEntrySerializer(serializers.ModelSerializer):
    """
    Waitlist entry serializer.
    """
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    patient_phone = serializers.CharField(source='patient.user.phone_number', read_only=True)
    appointment_type_name = serializers.CharField(source='appointment_type.name', read_only=True)
    preferred_provider_name = serializers.CharField(
        source='preferred_provider.get_full_name',
        read_only=True,
        allow_null=True
    )
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = WaitlistEntry
        fields = [
            'id', 'patient', 'patient_name', 'patient_phone',
            'appointment_type', 'appointment_type_name',
            'preferred_provider', 'preferred_provider_name',
            'facility', 'facility_name', 'earliest_acceptable_date',
            'latest_acceptable_date', 'preferred_times', 'priority',
            'priority_display', 'urgency_score', 'status', 'status_display',
            'matched_appointment', 'matched_at', 'notify_via_sms',
            'notify_via_email', 'notify_via_portal', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'urgency_score', 'matched_appointment', 'matched_at', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Validate waitlist entry."""
        earliest = data.get('earliest_acceptable_date')
        latest = data.get('latest_acceptable_date')
        
        if earliest and latest:
            if earliest > latest:
                raise serializers.ValidationError({
                    'latest_acceptable_date': 'Latest date must be after earliest date'
                })
        
        if earliest and earliest < timezone.now().date():
            raise serializers.ValidationError({
                'earliest_acceptable_date': 'Cannot set earliest date in the past'
            })
        
        return data


class SchedulingRuleSerializer(serializers.ModelSerializer):
    """
    Scheduling rule serializer.
    """
    rule_type_display = serializers.CharField(source='get_rule_type_display', read_only=True)
    
    class Meta:
        model = SchedulingRule
        fields = [
            'id', 'name', 'description', 'rule_type', 'rule_type_display',
            'rule_config', 'is_ml_optimized', 'ml_confidence',
            'last_ml_update', 'priority_order', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'is_ml_optimized', 'ml_confidence', 'last_ml_update', 'created_at', 'updated_at']
    
    def validate_rule_config(self, value):
        """Validate rule configuration JSON."""
        if not isinstance(value, dict):
            raise serializers.ValidationError("Rule config must be a JSON object")
        return value


class AppointmentReminderSerializer(serializers.ModelSerializer):
    """
    Appointment reminder serializer.
    """
    appointment_details = serializers.SerializerMethodField()
    reminder_type_display = serializers.CharField(source='get_reminder_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = AppointmentReminder
        fields = [
            'id', 'appointment', 'appointment_details', 'reminder_type',
            'reminder_type_display', 'scheduled_send_time', 'actual_sent_time',
            'status', 'status_display', 'message_content', 'delivery_status',
            'failure_reason', 'created_at'
        ]
        read_only_fields = ['id', 'actual_sent_time', 'delivery_status', 'failure_reason', 'created_at']
    
    def get_appointment_details(self, obj):
        """Get basic appointment info."""
        return {
            'patient_name': obj.appointment.patient.user.get_full_name(),
            'provider_name': obj.appointment.provider.get_full_name(),
            'date': obj.appointment.appointment_date,
            'time': obj.appointment.start_time
        }


class AvailableSlotSerializer(serializers.Serializer):
    """
    Serializer for available time slots (read-only).
    """
    date = serializers.DateField()
    start_time = serializers.TimeField()
    end_time = serializers.TimeField()
    provider_id = serializers.UUIDField()
    provider_name = serializers.CharField()
    facility_id = serializers.UUIDField()
    facility_name = serializers.CharField()
    confidence_score = serializers.FloatField(help_text="AI confidence this slot is suitable")


class SmartSchedulingSuggestionSerializer(serializers.Serializer):
    """
    AI-powered scheduling suggestion (read-only).
    """
    suggested_slots = AvailableSlotSerializer(many=True)
    reasoning = serializers.CharField(help_text="Why these slots were suggested")
    patient_preferences_matched = serializers.ListField(
        child=serializers.CharField(),
        help_text="Which patient preferences were considered"
    )
    optimization_factors = serializers.DictField(
        help_text="Factors considered in optimization"
    )
