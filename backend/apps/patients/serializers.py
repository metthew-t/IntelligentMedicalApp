"""
Serializers for patient models and patient portal.
"""
from rest_framework import serializers
from .models import (
    PatientProfile, Allergy, MedicalHistory, FamilyMember,
    PatientDocument, PortalActivity
)


class PatientProfileSerializer(serializers.ModelSerializer):
    """Serializer for PatientProfile model."""
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    age = serializers.SerializerMethodField()
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    
    class Meta:
        model = PatientProfile
        fields = [
            'id', 'user', 'full_name', 'medical_record_number', 'national_id',
            'date_of_birth', 'age', 'gender', 'blood_type', 'marital_status',
            'phone_primary', 'phone_secondary', 'email',
            'region', 'zone', 'woreda', 'kebele', 'house_number',
            'emergency_contact_name', 'emergency_contact_relationship', 'emergency_contact_phone',
            'insurance_provider', 'insurance_number', 'insurance_expiry_date',
            'portal_access_enabled', 'portal_activation_date', 'portal_last_access',
            'preferred_language', 'communication_preference',
            'photo', 'facility', 'facility_name', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'portal_last_access',
            'portal_activation_date'
        ]
    
    def get_age(self, obj):
        return obj.get_age()


class PatientProfileListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing patients."""
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    age = serializers.SerializerMethodField()
    
    class Meta:
        model = PatientProfile
        fields = [
            'id', 'full_name', 'medical_record_number', 'date_of_birth',
            'age', 'gender', 'phone_primary', 'is_active'
        ]
    
    def get_age(self, obj):
        return obj.get_age()


class AllergySerializer(serializers.ModelSerializer):
    """Serializer for Allergy model."""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)
    
    class Meta:
        model = Allergy
        fields = [
            'id', 'patient', 'patient_name', 'allergen', 'allergen_type',
            'severity', 'reaction', 'onset_date',
            'verified_by', 'verified_by_name', 'verified_at',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MedicalHistorySerializer(serializers.ModelSerializer):
    """Serializer for MedicalHistory model."""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    diagnosed_by_name = serializers.CharField(source='diagnosed_by.get_full_name', read_only=True)
    
    class Meta:
        model = MedicalHistory
        fields = [
            'id', 'patient', 'patient_name', 'condition', 'icd_code',
            'diagnosis_date', 'status', 'notes',
            'diagnosed_by', 'diagnosed_by_name',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FamilyMemberSerializer(serializers.ModelSerializer):
    """Serializer for FamilyMember model."""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    family_member_name = serializers.CharField(source='user.get_full_name', read_only=True)
    family_member_email = serializers.CharField(source='user.email', read_only=True)
    access_valid = serializers.SerializerMethodField()
    
    class Meta:
        model = FamilyMember
        fields = [
            'id', 'patient', 'patient_name', 'user', 'family_member_name',
            'family_member_email', 'relationship',
            'can_view_medical_records', 'can_schedule_appointments',
            'can_view_billing', 'can_communicate_providers',
            'authorized_by_patient', 'authorized_date', 'expires_at',
            'access_valid', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'authorized_date']
    
    def get_access_valid(self, obj):
        return obj.is_access_valid()


class PatientDocumentSerializer(serializers.ModelSerializer):
    """Serializer for PatientDocument model."""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = PatientDocument
        fields = [
            'id', 'patient', 'patient_name', 'title', 'document_type',
            'file', 'file_url', 'file_size', 'mime_type', 'description',
            'document_date', 'uploaded_by', 'uploaded_by_name',
            'visible_to_patient', 'facility', 'facility_name',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'file_size', 'mime_type']
    
    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
        return None


class PatientDocumentUploadSerializer(serializers.ModelSerializer):
    """Serializer for uploading patient documents."""
    
    class Meta:
        model = PatientDocument
        fields = [
            'patient', 'title', 'document_type', 'file',
            'description', 'document_date', 'visible_to_patient', 'facility'
        ]
    
    def validate_file(self, value):
        """Validate file size and type."""
        # Max file size: 10MB
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("File size cannot exceed 10MB.")
        
        # Allowed file types
        allowed_types = [
            'application/pdf',
            'image/jpeg',
            'image/png',
            'image/jpg',
            'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        ]
        
        if value.content_type not in allowed_types:
            raise serializers.ValidationError(
                "File type not allowed. Allowed types: PDF, JPEG, PNG, DOC, DOCX"
            )
        
        return value
    
    def create(self, validated_data):
        """Create document with file metadata."""
        file = validated_data.get('file')
        validated_data['file_size'] = file.size
        validated_data['mime_type'] = file.content_type
        validated_data['uploaded_by'] = self.context['request'].user
        
        return super().create(validated_data)


class PortalActivitySerializer(serializers.ModelSerializer):
    """Serializer for PortalActivity model."""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = PortalActivity
        fields = [
            'id', 'patient', 'patient_name', 'user', 'user_name',
            'activity_type', 'description', 'ip_address', 'user_agent',
            'timestamp'
        ]
        read_only_fields = ['id', 'timestamp']


class PatientPortalDashboardSerializer(serializers.Serializer):
    """Serializer for patient portal dashboard data."""
    patient_profile = PatientProfileSerializer()
    upcoming_appointments_count = serializers.IntegerField()
    unread_messages_count = serializers.IntegerField()
    new_lab_results_count = serializers.IntegerField()
    pending_bills_count = serializers.IntegerField()
    active_prescriptions_count = serializers.IntegerField()
    recent_activities = PortalActivitySerializer(many=True)
    allergies_count = serializers.IntegerField()
    medical_history_count = serializers.IntegerField()


class PatientMedicalRecordSummarySerializer(serializers.Serializer):
    """Serializer for comprehensive patient medical record summary."""
    patient_profile = PatientProfileSerializer()
    allergies = AllergySerializer(many=True)
    medical_history = MedicalHistorySerializer(many=True)
    recent_visits_count = serializers.IntegerField()
    total_prescriptions = serializers.IntegerField()
    total_lab_tests = serializers.IntegerField()
    total_imaging_studies = serializers.IntegerField()
    last_visit_date = serializers.DateField(allow_null=True)
    next_appointment_date = serializers.DateField(allow_null=True)
