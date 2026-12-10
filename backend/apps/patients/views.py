"""
Views for patient management and patient portal.
"""
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q
from django.utils import timezone

from .models import (
    PatientProfile, Allergy, MedicalHistory, FamilyMember,
    PatientDocument, PortalActivity
)
from .serializers import (
    PatientProfileSerializer, PatientProfileListSerializer,
    AllergySerializer, MedicalHistorySerializer, FamilyMemberSerializer,
    PatientDocumentSerializer, PatientDocumentUploadSerializer,
    PortalActivitySerializer, PatientPortalDashboardSerializer,
    PatientMedicalRecordSummarySerializer
)
from apps.core.permissions import IsDoctor, IsNurse, IsSystemAdmin


def log_portal_activity(patient, user, activity_type, description='', request=None):
    """Helper function to log portal activity."""
    ip_address = None
    user_agent = ''
    
    if request:
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_address = x_forwarded_for.split(',')[0]
        else:
            ip_address = request.META.get('REMOTE_ADDR')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    PortalActivity.objects.create(
        patient=patient,
        user=user,
        activity_type=activity_type,
        description=description,
        ip_address=ip_address,
        user_agent=user_agent
    )


class PatientProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for PatientProfile model."""
    queryset = PatientProfile.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['facility', 'gender', 'blood_type', 'portal_access_enabled']
    search_fields = [
        'medical_record_number', 'national_id', 'user__first_name',
        'user__last_name', 'user__email', 'phone_primary'
    ]
    ordering_fields = ['created_at', 'date_of_birth', 'user__last_name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PatientProfileListSerializer
        return PatientProfileSerializer
    
    def get_permissions(self):
        """Doctors and nurses can view, only system admins can delete."""
        if self.action in ['destroy']:
            return [IsSystemAdmin()]
        elif self.action in ['create', 'update', 'partial_update']:
            return [IsDoctor() | IsNurse()]
        return [permissions.IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """Get current user's patient profile."""
        try:
            patient = PatientProfile.objects.get(user=request.user, is_active=True)
            serializer = self.get_serializer(patient)
            
            # Log activity
            log_portal_activity(
                patient=patient,
                user=request.user,
                activity_type='view_records',
                description='Viewed own profile',
                request=request
            )
            
            # Update last portal access
            patient.update_portal_access()
            
            return Response(serializer.data)
        except PatientProfile.DoesNotExist:
            return Response(
                {'error': 'No patient profile found for current user.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['get'])
    def medical_summary(self, request, pk=None):
        """Get comprehensive medical record summary."""
        patient = self.get_object()
        
        # Build comprehensive summary
        summary_data = {
            'patient_profile': patient,
            'allergies': patient.allergies.filter(is_active=True),
            'medical_history': patient.medical_history.filter(is_active=True),
            'recent_visits_count': 0,  # TODO: Connect to encounters
            'total_prescriptions': 0,  # TODO: Connect to prescriptions
            'total_lab_tests': 0,  # TODO: Connect to laboratory
            'total_imaging_studies': 0,  # TODO: Connect to imaging
            'last_visit_date': None,  # TODO: Connect to encounters
            'next_appointment_date': None,  # TODO: Connect to appointments
        }
        
        serializer = PatientMedicalRecordSummarySerializer(summary_data)
        
        # Log activity
        log_portal_activity(
            patient=patient,
            user=request.user,
            activity_type='view_records',
            description='Viewed medical summary',
            request=request
        )
        
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def portal_dashboard(self, request, pk=None):
        """Get patient portal dashboard data."""
        patient = self.get_object()
        
        # Get recent activities
        recent_activities = PortalActivity.objects.filter(
            patient=patient
        ).order_by('-timestamp')[:10]
        
        # Build dashboard data
        dashboard_data = {
            'patient_profile': patient,
            'upcoming_appointments_count': 0,  # TODO: Connect to appointments
            'unread_messages_count': 0,  # TODO: Connect to messages
            'new_lab_results_count': 0,  # TODO: Connect to laboratory
            'pending_bills_count': 0,  # TODO: Connect to billing
            'active_prescriptions_count': 0,  # TODO: Connect to prescriptions
            'recent_activities': recent_activities,
            'allergies_count': patient.allergies.filter(is_active=True).count(),
            'medical_history_count': patient.medical_history.filter(is_active=True).count(),
        }
        
        serializer = PatientPortalDashboardSerializer(dashboard_data)
        
        # Log activity
        log_portal_activity(
            patient=patient,
            user=request.user,
            activity_type='login',
            description='Accessed portal dashboard',
            request=request
        )
        
        return Response(serializer.data)


class AllergyViewSet(viewsets.ModelViewSet):
    """ViewSet for Allergy model."""
    queryset = Allergy.objects.filter(is_active=True)
    serializer_class = AllergySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['patient', 'allergen_type', 'severity']
    ordering_fields = ['severity', 'allergen', 'onset_date']
    ordering = ['-severity', 'allergen']
    
    def get_permissions(self):
        """Only medical staff can create/update allergies."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsDoctor() | IsNurse()]
        return [permissions.IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Set verified_by when creating allergy."""
        serializer.save(
            verified_by=self.request.user,
            verified_at=timezone.now()
        )


class MedicalHistoryViewSet(viewsets.ModelViewSet):
    """ViewSet for MedicalHistory model."""
    queryset = MedicalHistory.objects.filter(is_active=True)
    serializer_class = MedicalHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = ['patient', 'status']
    search_fields = ['condition', 'icd_code']
    ordering_fields = ['diagnosis_date', 'condition']
    ordering = ['-diagnosis_date']
    
    def get_permissions(self):
        """Only doctors can create/update medical history."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsDoctor()]
        return [permissions.IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Set diagnosed_by when creating history."""
        serializer.save(diagnosed_by=self.request.user)


class FamilyMemberViewSet(viewsets.ModelViewSet):
    """ViewSet for FamilyMember model."""
    queryset = FamilyMember.objects.filter(is_active=True)
    serializer_class = FamilyMemberSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['patient', 'relationship', 'authorized_by_patient']
    
    def get_queryset(self):
        """Filter to show only relevant family members."""
        queryset = super().get_queryset()
        user = self.request.user
        
        # Admins see all
        if user.is_staff or user.is_superuser:
            return queryset
        
        # Patients see their own family members
        try:
            patient = PatientProfile.objects.get(user=user)
            return queryset.filter(patient=patient)
        except PatientProfile.DoesNotExist:
            pass
        
        # Family members see patients they have access to
        return queryset.filter(user=user)
    
    @action(detail=True, methods=['post'])
    def authorize(self, request, pk=None):
        """Patient authorizes family member access."""
        family_member = self.get_object()
        
        # Only patient can authorize
        if family_member.patient.user != request.user:
            return Response(
                {'error': 'Only the patient can authorize access.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        family_member.authorized_by_patient = True
        family_member.authorized_date = timezone.now()
        family_member.save(update_fields=['authorized_by_patient', 'authorized_date'])
        
        serializer = self.get_serializer(family_member)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """Patient revokes family member access."""
        family_member = self.get_object()
        
        # Only patient can revoke
        if family_member.patient.user != request.user:
            return Response(
                {'error': 'Only the patient can revoke access.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        family_member.authorized_by_patient = False
        family_member.is_active = False
        family_member.save(update_fields=['authorized_by_patient', 'is_active'])
        
        serializer = self.get_serializer(family_member)
        return Response(serializer.data)


class PatientDocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for PatientDocument model."""
    queryset = PatientDocument.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'document_type', 'facility', 'visible_to_patient']
    search_fields = ['title', 'description']
    ordering_fields = ['document_date', 'created_at', 'title']
    ordering = ['-document_date', '-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PatientDocumentUploadSerializer
        return PatientDocumentSerializer
    
    def get_queryset(self):
        """Filter documents based on user role."""
        queryset = super().get_queryset()
        user = self.request.user
        
        # Medical staff see all documents
        if user.has_role('doctor') or user.has_role('nurse') or user.is_staff:
            return queryset
        
        # Patients see only their visible documents
        try:
            patient = PatientProfile.objects.get(user=user)
            return queryset.filter(patient=patient, visible_to_patient=True)
        except PatientProfile.DoesNotExist:
            pass
        
        # Family members see documents if authorized
        family_access = FamilyMember.objects.filter(
            user=user,
            is_active=True,
            authorized_by_patient=True
        ).values_list('patient_id', flat=True)
        
        return queryset.filter(
            patient_id__in=family_access,
            visible_to_patient=True
        )
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download document and log activity."""
        document = self.get_object()
        
        # Log activity
        log_portal_activity(
            patient=document.patient,
            user=request.user,
            activity_type='download_document',
            description=f'Downloaded: {document.title}',
            request=request
        )
        
        # Return file URL
        serializer = self.get_serializer(document)
        return Response({
            'document': serializer.data,
            'download_url': serializer.data['file_url']
        })


class PortalActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for PortalActivity model (read-only for auditing)."""
    queryset = PortalActivity.objects.all()
    serializer_class = PortalActivitySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['patient', 'user', 'activity_type']
    ordering_fields = ['timestamp']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """Filter activities based on user role."""
        queryset = super().get_queryset()
        user = self.request.user
        
        # Admins and medical staff see all
        if user.is_staff or user.has_role('doctor'):
            return queryset
        
        # Patients see only their own activities
        try:
            patient = PatientProfile.objects.get(user=user)
            return queryset.filter(patient=patient)
        except PatientProfile.DoesNotExist:
            return queryset.none()
