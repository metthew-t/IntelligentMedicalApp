"""
Serializers for prescriptions app.
"""
from rest_framework import serializers
from .models import (
    Medication,
    Pharmacy,
    Prescription,
    PrescriptionItem,
    PrescriptionRefill,
    MedicationAllergy
)


class MedicationSerializer(serializers.ModelSerializer):
    """Serializer for medication master data."""
    
    class Meta:
        model = Medication
        fields = [
            'id', 'name', 'generic_name', 'brand_names',
            'drug_class', 'category', 'rxcui', 'ndc', 'atc_code',
            'dosage_forms', 'strengths', 'routes',
            'is_controlled', 'schedule', 'is_high_risk', 'requires_monitoring',
            'indications', 'contraindications', 'side_effects', 'warnings',
            'drug_interactions', 'food_interactions',
            'is_active', 'is_otc',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PharmacySerializer(serializers.ModelSerializer):
    """Serializer for pharmacy information."""
    
    full_address = serializers.SerializerMethodField()
    
    class Meta:
        model = Pharmacy
        fields = [
            'id', 'facility', 'name', 'license_number',
            'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country',
            'full_address', 'phone', 'fax', 'email', 'website',
            'hours_of_operation', 'is_24_hour', 'accepts_e_prescriptions', 'offers_delivery',
            'ncpdp_id', 'npi', 'is_active', 'is_preferred', 'network_type',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'full_address']
    
    def get_full_address(self, obj):
        """Return formatted full address."""
        parts = [obj.address_line1]
        if obj.address_line2:
            parts.append(obj.address_line2)
        parts.extend([obj.city, obj.state, obj.postal_code])
        return ', '.join(parts)


class PrescriptionItemSerializer(serializers.ModelSerializer):
    """Serializer for prescription items."""
    
    medication_details = MedicationSerializer(source='medication', read_only=True)
    sig = serializers.SerializerMethodField()
    
    class Meta:
        model = PrescriptionItem
        fields = [
            'id', 'prescription', 'medication', 'medication_details',
            'medication_name', 'dosage_form', 'strength', 'route',
            'dosage_instruction', 'dose', 'frequency', 'duration',
            'quantity', 'quantity_unit', 'days_supply',
            'is_prn', 'prn_reason', 'additional_instructions',
            'sig', 'is_active', 'discontinuation_reason', 'discontinued_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'medication_details', 'sig']
    
    def get_sig(self, obj):
        """Return prescription signature (complete instructions)."""
        sig_parts = [f"Take {obj.dose}"]
        sig_parts.append(obj.frequency)
        if obj.route and obj.route != 'oral':
            sig_parts.append(f"({obj.route})")
        if obj.is_prn and obj.prn_reason:
            sig_parts.append(f"as needed for {obj.prn_reason}")
        if obj.duration:
            sig_parts.append(f"for {obj.duration}")
        return ' '.join(sig_parts)


class PrescriptionRefillSerializer(serializers.ModelSerializer):
    """Serializer for prescription refills."""
    
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.get_full_name', read_only=True)
    prescription_number = serializers.CharField(source='prescription.prescription_number', read_only=True)
    
    class Meta:
        model = PrescriptionRefill
        fields = [
            'id', 'prescription', 'prescription_number',
            'requested_at', 'requested_by', 'requested_by_name', 'request_method',
            'status', 'reviewed_by', 'reviewed_by_name', 'reviewed_at', 'denial_reason',
            'dispensed_at', 'dispensed_by', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'prescription_number',
            'requested_by_name', 'reviewed_by_name'
        ]


class PrescriptionSerializer(serializers.ModelSerializer):
    """Serializer for prescriptions."""
    
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    prescriber_name = serializers.CharField(source='prescriber.get_full_name', read_only=True)
    pharmacy_name = serializers.CharField(source='pharmacy.name', read_only=True)
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Prescription
        fields = [
            'id', 'facility', 'prescription_number',
            'patient', 'patient_name', 'prescriber', 'prescriber_name',
            'pharmacy', 'pharmacy_name', 'appointment',
            'prescribed_date', 'diagnosis', 'diagnosis_codes',
            'status', 'is_electronic', 'sent_to_pharmacy_at', 'pharmacy_acknowledged_at',
            'dispensed_at', 'dispensed_by',
            'refills_allowed', 'refills_remaining', 'valid_until',
            'pharmacy_notes', 'patient_instructions', 'substitution_allowed',
            'electronic_signature', 'signature_timestamp',
            'prior_authorization_required', 'prior_authorization_number',
            'items_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at',
            'patient_name', 'prescriber_name', 'pharmacy_name', 'items_count'
        ]
    
    def get_items_count(self, obj):
        """Return number of medications on prescription."""
        return obj.items.filter(is_active=True).count()


class PrescriptionDetailSerializer(PrescriptionSerializer):
    """Detailed prescription serializer with nested items and refills."""
    
    items = PrescriptionItemSerializer(many=True, read_only=True)
    refills = PrescriptionRefillSerializer(many=True, read_only=True)
    patient_details = serializers.SerializerMethodField()
    pharmacy_details = PharmacySerializer(source='pharmacy', read_only=True)
    
    class Meta(PrescriptionSerializer.Meta):
        fields = PrescriptionSerializer.Meta.fields + [
            'items', 'refills', 'patient_details', 'pharmacy_details'
        ]
    
    def get_patient_details(self, obj):
        """Return patient information."""
        patient = obj.patient
        return {
            'id': patient.id,
            'name': patient.user.get_full_name(),
            'date_of_birth': patient.date_of_birth,
            'phone': patient.user.phone,
            'email': patient.user.email,
        }


class MedicationAllergySerializer(serializers.ModelSerializer):
    """Serializer for medication allergies."""
    
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    documented_by_name = serializers.CharField(source='documented_by.get_full_name', read_only=True)
    medication_details = MedicationSerializer(source='medication', read_only=True)
    
    class Meta:
        model = MedicationAllergy
        fields = [
            'id', 'patient', 'patient_name', 'medication', 'medication_details',
            'allergen_name', 'allergen_type', 'severity', 'reaction_type',
            'symptoms', 'onset_date', 'documented_by', 'documented_by_name',
            'verified', 'is_active', 'resolution_notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at',
            'patient_name', 'documented_by_name', 'medication_details'
        ]


class PrescriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating prescriptions with items."""
    
    items = PrescriptionItemSerializer(many=True)
    
    class Meta:
        model = Prescription
        fields = [
            'facility', 'patient', 'prescriber', 'pharmacy', 'appointment',
            'diagnosis', 'diagnosis_codes', 'is_electronic',
            'refills_allowed', 'valid_until',
            'pharmacy_notes', 'patient_instructions', 'substitution_allowed',
            'prior_authorization_required', 'prior_authorization_number',
            'items'
        ]
    
    def create(self, validated_data):
        """Create prescription with items."""
        items_data = validated_data.pop('items')
        
        # Generate prescription number
        import datetime
        timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        prescription_number = f"RX{timestamp}"
        
        # Create prescription
        prescription = Prescription.objects.create(
            prescription_number=prescription_number,
            refills_remaining=validated_data.get('refills_allowed', 0),
            **validated_data
        )
        
        # Create items
        for item_data in items_data:
            PrescriptionItem.objects.create(
                prescription=prescription,
                **item_data
            )
        
        return prescription
