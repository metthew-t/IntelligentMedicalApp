"""
Telemedicine serializers.
"""
from rest_framework import serializers
from .models import (
    VideoConsultation,
    VirtualWaitingRoom,
    ConsultationNote,
    VitalSigns,
    ScreenShare,
    ConsultationPrescription
)


class VideoConsultationSerializer(serializers.ModelSerializer):
    """Serializer for video consultations."""
    
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    actual_duration_minutes = serializers.SerializerMethodField()
    is_in_progress = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = VideoConsultation
        fields = [
            'id', 'patient', 'patient_name', 'provider', 'provider_name',
            'facility', 'facility_name', 'appointment', 'consultation_type',
            'chief_complaint', 'scheduled_start', 'scheduled_duration_minutes',
            'actual_start_time', 'actual_end_time', 'actual_duration_minutes',
            'status', 'platform', 'room_id', 'meeting_url',
            'access_token_patient', 'access_token_provider', 'is_recorded',
            'recording_consent_patient', 'recording_url', 'video_quality_rating',
            'audio_quality_rating', 'connection_issues', 'technical_notes',
            'patient_satisfaction_rating', 'patient_feedback',
            'billed_duration_minutes', 'billing_code', 'metadata',
            'is_in_progress', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'actual_start_time', 'actual_end_time', 'created_at', 'updated_at'
        ]
    
    def get_actual_duration_minutes(self, obj):
        """Get actual consultation duration."""
        return obj.get_actual_duration_minutes()


class VideoConsultationCreateSerializer(serializers.Serializer):
    """Serializer for creating video consultations."""
    
    patient_id = serializers.UUIDField()
    provider_id = serializers.UUIDField(required=False)
    facility_id = serializers.UUIDField()
    appointment_id = serializers.UUIDField(required=False, allow_null=True)
    consultation_type = serializers.ChoiceField(
        choices=['initial', 'follow_up', 'urgent_care', 'specialist', 'mental_health', 'chronic_care'],
        default='initial'
    )
    chief_complaint = serializers.CharField(required=False, allow_blank=True)
    scheduled_start = serializers.DateTimeField()
    scheduled_duration_minutes = serializers.IntegerField(default=30)
    platform = serializers.ChoiceField(
        choices=['webrtc', 'zoom', 'teams', 'meet', 'custom'],
        default='webrtc'
    )


class VirtualWaitingRoomSerializer(serializers.ModelSerializer):
    """Serializer for virtual waiting room."""
    
    patient_name = serializers.CharField(source='consultation.patient.user.get_full_name', read_only=True)
    provider_name = serializers.CharField(source='consultation.provider.get_full_name', read_only=True)
    consultation_id = serializers.UUIDField(source='consultation.id', read_only=True)
    
    class Meta:
        model = VirtualWaitingRoom
        fields = [
            'id', 'consultation', 'consultation_id', 'patient_name', 'provider_name',
            'patient_joined_at', 'patient_ready', 'questionnaire_completed',
            'questionnaire_data', 'video_test_passed', 'audio_test_passed',
            'browser_compatible', 'estimated_wait_minutes', 'queue_position',
            'provider_notified', 'provider_notified_at', 'patient_still_waiting',
            'patient_left_at'
        ]
        read_only_fields = [
            'id', 'patient_joined_at', 'provider_notified', 'provider_notified_at'
        ]


class ConsultationNoteSerializer(serializers.ModelSerializer):
    """Serializer for consultation notes."""
    
    signed_by_name = serializers.CharField(source='signed_by.get_full_name', read_only=True)
    consultation_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = ConsultationNote
        fields = [
            'id', 'consultation', 'subjective', 'objective', 'assessment', 'plan',
            'history_of_present_illness', 'review_of_systems', 'past_medical_history',
            'medications_reviewed', 'allergies_reviewed', 'diagnoses',
            'follow_up_required', 'follow_up_timeframe', 'signed_by',
            'signed_by_name', 'signed_at', 'consultation_summary',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'signed_by', 'signed_at', 'created_at', 'updated_at']
    
    def get_consultation_summary(self, obj):
        """Get brief summary of consultation."""
        return {
            'patient': obj.consultation.patient.user.get_full_name(),
            'provider': obj.consultation.provider.get_full_name(),
            'date': obj.consultation.scheduled_start.date(),
            'type': obj.consultation.consultation_type,
        }


class VitalSignsSerializer(serializers.ModelSerializer):
    """Serializer for vital signs."""
    
    class Meta:
        model = VitalSigns
        fields = [
            'id', 'consultation', 'recorded_at', 'source', 'device_name',
            'temperature_celsius', 'blood_pressure_systolic', 'blood_pressure_diastolic',
            'heart_rate_bpm', 'respiratory_rate', 'oxygen_saturation',
            'weight_kg', 'height_cm', 'bmi', 'blood_glucose_mgdl', 'pain_level',
            'notes', 'out_of_normal_range'
        ]
        read_only_fields = ['id', 'recorded_at', 'bmi']


class ScreenShareSerializer(serializers.ModelSerializer):
    """Serializer for screen sharing sessions."""
    
    shared_by_name = serializers.CharField(source='shared_by.get_full_name', read_only=True)
    duration_minutes = serializers.SerializerMethodField()
    
    class Meta:
        model = ScreenShare
        fields = [
            'id', 'consultation', 'shared_by', 'shared_by_name',
            'started_at', 'ended_at', 'duration_minutes', 'content_type',
            'file_url', 'file_name', 'description'
        ]
        read_only_fields = ['id', 'started_at']
    
    def get_duration_minutes(self, obj):
        """Calculate duration if ended."""
        if obj.started_at and obj.ended_at:
            duration = obj.ended_at - obj.started_at
            return int(duration.total_seconds() / 60)
        return None


class ConsultationPrescriptionSerializer(serializers.ModelSerializer):
    """Serializer for consultation prescriptions."""
    
    class Meta:
        model = ConsultationPrescription
        fields = [
            'id', 'consultation', 'prescription', 'medication_name', 'dosage',
            'frequency', 'duration', 'instructions', 'sent_to_pharmacy',
            'sent_at', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'sent_at', 'created_at', 'updated_at']


class VideoConsultationDetailSerializer(VideoConsultationSerializer):
    """Detailed serializer with nested related objects."""
    
    waiting_room = VirtualWaitingRoomSerializer(read_only=True)
    notes = ConsultationNoteSerializer(many=True, read_only=True)
    vital_signs = VitalSignsSerializer(many=True, read_only=True)
    screen_shares = ScreenShareSerializer(many=True, read_only=True)
    prescriptions = ConsultationPrescriptionSerializer(many=True, read_only=True)
    
    class Meta(VideoConsultationSerializer.Meta):
        fields = VideoConsultationSerializer.Meta.fields + [
            'waiting_room', 'notes', 'vital_signs', 'screen_shares', 'prescriptions'
        ]
