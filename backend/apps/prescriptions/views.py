"""
Views for prescriptions app.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import timedelta

from .models import (
    Medication,
    Pharmacy,
    Prescription,
    PrescriptionItem,
    PrescriptionRefill,
    MedicationAllergy
)
from .serializers import (
    MedicationSerializer,
    PharmacySerializer,
    PrescriptionSerializer,
    PrescriptionDetailSerializer,
    PrescriptionItemSerializer,
    PrescriptionRefillSerializer,
    MedicationAllergySerializer,
    PrescriptionCreateSerializer
)
from apps.core.permissions import IsStaffUser, IsFacilityStaff


class MedicationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for medication master data.
    """
    queryset = Medication.objects.all()
    serializer_class = MedicationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'is_controlled', 'is_active', 'is_otc']
    search_fields = ['name', 'generic_name', 'drug_class']
    ordering_fields = ['name', 'category', 'created_at']
    ordering = ['name']
    
    @action(detail=False, methods=['get'])
    def search_by_name(self, request):
        """Search medications by name (for autocomplete)."""
        query = request.query_params.get('q', '')
        if len(query) < 2:
            return Response({'results': []})
        
        medications = self.queryset.filter(
            Q(name__icontains=query) | Q(generic_name__icontains=query),
            is_active=True
        )[:20]
        
        serializer = self.get_serializer(medications, many=True)
        return Response({'results': serializer.data})
    
    @action(detail=True, methods=['get'])
    def interactions(self, request, pk=None):
        """Get drug interactions for a medication."""
        medication = self.get_object()
        return Response({
            'medication': medication.name,
            'drug_interactions': medication.drug_interactions,
            'food_interactions': medication.food_interactions,
            'warnings': medication.warnings
        })
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get medications grouped by category."""
        categories = Medication.objects.filter(is_active=True).values(
            'category'
        ).annotate(
            count=Count('id')
        ).order_by('category')
        
        return Response({'categories': list(categories)})


class PharmacyViewSet(viewsets.ModelViewSet):
    """
    ViewSet for pharmacy management.
    """
    queryset = Pharmacy.objects.all()
    serializer_class = PharmacySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['facility', 'is_active', 'is_preferred', 'network_type', 'city']
    search_fields = ['name', 'city', 'license_number']
    ordering_fields = ['name', 'city', 'created_at']
    ordering = ['name']
    
    def get_queryset(self):
        """Filter by facility if user has facility access."""
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filter by facility for non-admin users
        if not user.is_superuser and hasattr(user, 'patient_profile'):
            # Patients see preferred pharmacies in their facility
            facility = getattr(user.patient_profile, 'facility', None)
            if facility:
                queryset = queryset.filter(facility=facility, is_active=True)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def preferred(self, request):
        """Get preferred pharmacies for facility."""
        facility_id = request.query_params.get('facility')
        if facility_id:
            pharmacies = self.queryset.filter(
                facility_id=facility_id,
                is_preferred=True,
                is_active=True
            )
        else:
            pharmacies = self.queryset.filter(is_preferred=True, is_active=True)
        
        serializer = self.get_serializer(pharmacies, many=True)
        return Response({'pharmacies': serializer.data})
    
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get pharmacy statistics."""
        pharmacy = self.get_object()
        
        # Count prescriptions
        total_prescriptions = pharmacy.prescriptions.count()
        active_prescriptions = pharmacy.prescriptions.filter(
            status__in=['active', 'sent', 'in_progress']
        ).count()
        
        # Recent activity
        last_30_days = timezone.now() - timedelta(days=30)
        recent_prescriptions = pharmacy.prescriptions.filter(
            prescribed_date__gte=last_30_days
        ).count()
        
        return Response({
            'pharmacy': pharmacy.name,
            'total_prescriptions': total_prescriptions,
            'active_prescriptions': active_prescriptions,
            'recent_prescriptions_30d': recent_prescriptions
        })


class PrescriptionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for prescription management.
    """
    queryset = Prescription.objects.all()
    permission_classes = [IsAuthenticated]
    filterset_fields = ['patient', 'prescriber', 'pharmacy', 'facility', 'status']
    search_fields = ['prescription_number', 'patient__user__first_name', 'patient__user__last_name']
    ordering_fields = ['prescribed_date', 'status', 'created_at']
    ordering = ['-prescribed_date']
    
    def get_serializer_class(self):
        """Use different serializers for different actions."""
        if self.action == 'retrieve':
            return PrescriptionDetailSerializer
        elif self.action == 'create':
            return PrescriptionCreateSerializer
        return PrescriptionSerializer
    
    def get_queryset(self):
        """Filter prescriptions based on user role."""
        queryset = super().get_queryset()
        user = self.request.user
        
        # Patients see only their own prescriptions
        if hasattr(user, 'patient_profile'):
            queryset = queryset.filter(patient=user.patient_profile)
        # Providers see prescriptions they wrote
        elif not user.is_superuser:
            queryset = queryset.filter(prescriber=user)
        
        return queryset.select_related('patient', 'prescriber', 'pharmacy', 'facility')
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active prescriptions."""
        queryset = self.get_queryset().filter(
            status__in=['active', 'sent', 'in_progress', 'ready']
        )
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent prescriptions (last 30 days)."""
        last_30_days = timezone.now() - timedelta(days=30)
        queryset = self.get_queryset().filter(prescribed_date__gte=last_30_days)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def send_to_pharmacy(self, request, pk=None):
        """Send prescription to pharmacy electronically."""
        prescription = self.get_object()
        
        if not prescription.pharmacy:
            return Response(
                {'error': 'No pharmacy selected'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if prescription.status != 'active':
            return Response(
                {'error': 'Only active prescriptions can be sent'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        prescription.send_to_pharmacy()
        
        serializer = self.get_serializer(prescription)
        return Response({
            'message': f'Prescription sent to {prescription.pharmacy.name}',
            'prescription': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def mark_dispensed(self, request, pk=None):
        """Mark prescription as dispensed."""
        prescription = self.get_object()
        
        # Only pharmacy staff or admin can mark as dispensed
        if not (request.user.is_staff or request.user.is_superuser):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        prescription.mark_dispensed()
        
        serializer = self.get_serializer(prescription)
        return Response({
            'message': 'Prescription marked as dispensed',
            'prescription': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a prescription."""
        prescription = self.get_object()
        
        if prescription.status in ['dispensed', 'completed']:
            return Response(
                {'error': 'Cannot cancel dispensed or completed prescriptions'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        prescription.status = 'cancelled'
        prescription.save(update_fields=['status'])
        
        serializer = self.get_serializer(prescription)
        return Response({
            'message': 'Prescription cancelled',
            'prescription': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get prescription statistics."""
        queryset = self.get_queryset()
        
        # Status counts
        status_counts = {}
        for status_choice, _ in Prescription._meta.get_field('status').choices:
            status_counts[status_choice] = queryset.filter(status=status_choice).count()
        
        # Refill statistics
        total_with_refills = queryset.filter(refills_allowed__gt=0).count()
        avg_refills = queryset.aggregate(avg=Avg('refills_allowed'))['avg'] or 0
        
        # Recent trends
        last_30_days = timezone.now() - timedelta(days=30)
        recent_count = queryset.filter(prescribed_date__gte=last_30_days).count()
        
        return Response({
            'total_prescriptions': queryset.count(),
            'status_counts': status_counts,
            'prescriptions_with_refills': total_with_refills,
            'average_refills_allowed': round(avg_refills, 2),
            'recent_prescriptions_30d': recent_count
        })


class PrescriptionItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for prescription items.
    """
    queryset = PrescriptionItem.objects.all()
    serializer_class = PrescriptionItemSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['prescription', 'medication', 'is_active']
    ordering = ['created_at']
    
    @action(detail=True, methods=['post'])
    def discontinue(self, request, pk=None):
        """Discontinue a prescription item."""
        item = self.get_object()
        reason = request.data.get('reason', '')
        
        item.is_active = False
        item.discontinuation_reason = reason
        item.discontinued_at = timezone.now()
        item.save()
        
        serializer = self.get_serializer(item)
        return Response({
            'message': 'Prescription item discontinued',
            'item': serializer.data
        })


class PrescriptionRefillViewSet(viewsets.ModelViewSet):
    """
    ViewSet for prescription refill requests.
    """
    queryset = PrescriptionRefill.objects.all()
    serializer_class = PrescriptionRefillSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['prescription', 'status', 'requested_by']
    ordering = ['-requested_at']
    
    def get_queryset(self):
        """Filter refills based on user role."""
        queryset = super().get_queryset()
        user = self.request.user
        
        # Patients see only their own refill requests
        if hasattr(user, 'patient_profile'):
            queryset = queryset.filter(prescription__patient=user.patient_profile)
        
        return queryset.select_related('prescription', 'requested_by', 'reviewed_by')
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get pending refill requests."""
        queryset = self.get_queryset().filter(status='pending')
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a refill request."""
        refill = self.get_object()
        
        # Only prescribers or admin can approve
        if not (request.user.is_staff or request.user.is_superuser or
                request.user == refill.prescription.prescriber):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if refill.status != 'pending':
            return Response(
                {'error': 'Only pending refills can be approved'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        success = refill.approve(request.user)
        
        if not success:
            return Response(
                {'error': 'No refills remaining on prescription'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(refill)
        return Response({
            'message': 'Refill approved',
            'refill': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def deny(self, request, pk=None):
        """Deny a refill request."""
        refill = self.get_object()
        reason = request.data.get('reason', '')
        
        # Only prescribers or admin can deny
        if not (request.user.is_staff or request.user.is_superuser or
                request.user == refill.prescription.prescriber):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if refill.status != 'pending':
            return Response(
                {'error': 'Only pending refills can be denied'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        refill.deny(request.user, reason)
        
        serializer = self.get_serializer(refill)
        return Response({
            'message': 'Refill denied',
            'refill': serializer.data
        })


class MedicationAllergyViewSet(viewsets.ModelViewSet):
    """
    ViewSet for medication allergies.
    """
    queryset = MedicationAllergy.objects.all()
    serializer_class = MedicationAllergySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['patient', 'severity', 'is_active', 'verified']
    search_fields = ['allergen_name', 'symptoms']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter allergies based on user role."""
        queryset = super().get_queryset()
        user = self.request.user
        
        # Patients see only their own allergies
        if hasattr(user, 'patient_profile'):
            queryset = queryset.filter(patient=user.patient_profile)
        
        return queryset.select_related('patient', 'medication', 'documented_by')
    
    @action(detail=False, methods=['get'])
    def by_patient(self, request):
        """Get all active allergies for a patient."""
        patient_id = request.query_params.get('patient_id')
        
        if not patient_id:
            return Response(
                {'error': 'patient_id required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        allergies = self.get_queryset().filter(
            patient_id=patient_id,
            is_active=True
        )
        
        serializer = self.get_serializer(allergies, many=True)
        return Response({'allergies': serializer.data})
    
    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        """Verify an allergy."""
        allergy = self.get_object()
        
        # Only healthcare providers can verify
        if not (request.user.is_staff or request.user.is_superuser):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        allergy.verified = True
        allergy.save(update_fields=['verified'])
        
        serializer = self.get_serializer(allergy)
        return Response({
            'message': 'Allergy verified',
            'allergy': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Mark allergy as resolved/inactive."""
        allergy = self.get_object()
        notes = request.data.get('notes', '')
        
        allergy.is_active = False
        allergy.resolution_notes = notes
        allergy.save()
        
        serializer = self.get_serializer(allergy)
        return Response({
            'message': 'Allergy marked as resolved',
            'allergy': serializer.data
        })
