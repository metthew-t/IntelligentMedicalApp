"""
Telemedicine views and API endpoints.
"""
import uuid
from datetime import timedelta
from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter

from apps.core.permissions import IsStaffUser, IsClinicalStaff
from .models import (
    VideoConsultation,
    VirtualWaitingRoom,
    ConsultationNote,
    VitalSigns,
    ScreenShare,
    ConsultationPrescription
)
from .serializers import (
    VideoConsultationSerializer,
    VideoConsultationCreateSerializer,
    VideoConsultationDetailSerializer,
    VirtualWaitingRoomSerializer,
    ConsultationNoteSerializer,
    VitalSignsSerializer,
    ScreenShareSerializer,
    ConsultationPrescriptionSerializer
)


class VideoConsultationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for video consultations.
    """
    queryset = VideoConsultation.objects.select_related(
        'patient__user', 'provider', 'facility', 'appointment'
    ).prefetch_related('notes', 'vital_signs', 'screen_shares', 'prescriptions')
    serializer_class = VideoConsultationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter consultations by user role."""
        user = self.request.user
        
        # Staff can see all consultations at their facilities
        if user.is_staff:
            facilities = user.get_facilities()
            if facilities:
                return self.queryset.filter(facility__in=facilities)
            return self.queryset
        
        # Patients see their own consultations
        return self.queryset.filter(patient__user=user)
    
    def get_serializer_class(self):
        """Use different serializers for different actions."""
        if self.action == 'retrieve':
            return VideoConsultationDetailSerializer
        elif self.action == 'create':
            return VideoConsultationCreateSerializer
        return VideoConsultationSerializer
    
    def create(self, request, *args, **kwargs):
        """Create new video consultation."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get related objects
        from apps.patients.models import PatientProfile
        from apps.accounts.models import User
        from apps.organizations.models import Facility
        
        try:
            patient = PatientProfile.objects.get(id=serializer.validated_data['patient_id'])
        except PatientProfile.DoesNotExist:
            return Response(
                {'error': 'Patient not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Provider defaults to current user if not specified
        provider_id = serializer.validated_data.get('provider_id')
        if provider_id:
            try:
                provider = User.objects.get(id=provider_id)
            except User.DoesNotExist:
                return Response(
                    {'error': 'Provider not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            provider = request.user
        
        try:
            facility = Facility.objects.get(id=serializer.validated_data['facility_id'])
        except Facility.DoesNotExist:
            return Response(
                {'error': 'Facility not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get appointment if specified
        appointment = None
        appointment_id = serializer.validated_data.get('appointment_id')
        if appointment_id:
            from apps.appointments.models import Appointment
            try:
                appointment = Appointment.objects.get(id=appointment_id)
            except Appointment.DoesNotExist:
                pass
        
        # Generate room ID
        room_id = f"room_{uuid.uuid4().hex[:12]}"
        
        # Create consultation
        consultation = VideoConsultation.objects.create(
            patient=patient,
            provider=provider,
            facility=facility,
            appointment=appointment,
            consultation_type=serializer.validated_data.get('consultation_type', 'initial'),
            chief_complaint=serializer.validated_data.get('chief_complaint', ''),
            scheduled_start=serializer.validated_data['scheduled_start'],
            scheduled_duration_minutes=serializer.validated_data.get('scheduled_duration_minutes', 30),
            platform=serializer.validated_data.get('platform', 'webrtc'),
            room_id=room_id,
            status='scheduled'
        )
        
        # Send notifications
        from apps.notifications.services import NotificationService
        
        NotificationService.create_notification(
            recipient=patient.user,
            channel='email',
            message='',
            template_code='appointment_confirmed',
            template_context={
                'patient_name': patient.user.get_full_name(),
                'doctor_name': provider.get_full_name(),
                'appointment_date': consultation.scheduled_start.strftime('%B %d, %Y'),
                'appointment_time': consultation.scheduled_start.strftime('%I:%M %p'),
                'facility_name': facility.name,
                'appointment_type': 'Video Consultation',
            },
            priority='normal',
            category='appointment',
            send_immediately=True
        )
        
        response_serializer = VideoConsultationSerializer(consultation)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @extend_schema(
        summary="Get upcoming consultations",
        description="Get scheduled upcoming video consultations"
    )
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming consultations."""
        now = timezone.now()
        consultations = self.get_queryset().filter(
            scheduled_start__gte=now,
            status__in=['scheduled', 'waiting', 'ready']
        ).order_by('scheduled_start')
        
        serializer = self.get_serializer(consultations, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Get today's consultations",
        description="Get all consultations scheduled for today"
    )
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's consultations."""
        today = timezone.now().date()
        consultations = self.get_queryset().filter(
            scheduled_start__date=today
        ).order_by('scheduled_start')
        
        serializer = self.get_serializer(consultations, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Start consultation",
        description="Mark consultation as started (in progress)"
    )
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start video consultation."""
        consultation = self.get_object()
        
        if consultation.status not in ['scheduled', 'waiting', 'ready']:
            return Response(
                {'error': f'Cannot start consultation with status: {consultation.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        consultation.start_consultation()
        
        serializer = self.get_serializer(consultation)
        return Response(serializer.data)
    
    @extend_schema(
        summary="End consultation",
        description="Mark consultation as completed"
    )
    @action(detail=True, methods=['post'])
    def end(self, request, pk=None):
        """End video consultation."""
        consultation = self.get_object()
        
        if consultation.status != 'in_progress':
            return Response(
                {'error': 'Only in-progress consultations can be ended'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        consultation.end_consultation()
        
        serializer = self.get_serializer(consultation)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Join waiting room",
        description="Patient joins virtual waiting room"
    )
    @action(detail=True, methods=['post'])
    def join_waiting_room(self, request, pk=None):
        """Join virtual waiting room."""
        consultation = self.get_object()
        
        # Create or get waiting room
        waiting_room, created = VirtualWaitingRoom.objects.get_or_create(
            consultation=consultation,
            defaults={
                'patient_joined_at': timezone.now(),
            }
        )
        
        if not created:
            # Update join time if rejoining
            waiting_room.patient_joined_at = timezone.now()
            waiting_room.patient_still_waiting = True
            waiting_room.save()
        
        # Update consultation status
        consultation.status = 'waiting'
        consultation.save(update_fields=['status'])
        
        serializer = VirtualWaitingRoomSerializer(waiting_room)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Mark patient ready",
        description="Mark patient as ready after completing pre-visit checks"
    )
    @action(detail=True, methods=['post'])
    def mark_ready(self, request, pk=None):
        """Mark patient as ready for consultation."""
        consultation = self.get_object()
        
        try:
            waiting_room = consultation.waiting_room
        except VirtualWaitingRoom.DoesNotExist:
            return Response(
                {'error': 'Patient not in waiting room'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update waiting room
        waiting_room.mark_ready()
        
        # Update consultation status
        consultation.status = 'ready'
        consultation.save(update_fields=['status'])
        
        serializer = VirtualWaitingRoomSerializer(waiting_room)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Get statistics",
        description="Get consultation statistics"
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get consultation statistics."""
        from django.db.models import Count, Avg
        
        qs = self.get_queryset()
        
        stats = {
            'total': qs.count(),
            'by_status': dict(qs.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_type': dict(qs.values('consultation_type').annotate(count=Count('id')).values_list('consultation_type', 'count')),
            'avg_satisfaction': qs.filter(patient_satisfaction_rating__isnull=False).aggregate(Avg('patient_satisfaction_rating'))['patient_satisfaction_rating__avg'],
            'completion_rate': round(qs.filter(status='completed').count() / qs.count() * 100, 2) if qs.count() > 0 else 0,
        }
        
        return Response(stats)


class VirtualWaitingRoomViewSet(viewsets.ModelViewSet):
    """
    ViewSet for virtual waiting room management.
    """
    queryset = VirtualWaitingRoom.objects.select_related(
        'consultation__patient__user', 'consultation__provider'
    )
    serializer_class = VirtualWaitingRoomSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by user permissions."""
        user = self.request.user
        
        if user.is_staff:
            # Providers see patients waiting for them
            return self.queryset.filter(
                consultation__provider=user,
                patient_still_waiting=True
            )
        
        # Patients see their own waiting room
        return self.queryset.filter(consultation__patient__user=user)
    
    @extend_schema(
        summary="Get current queue",
        description="Get all patients currently waiting"
    )
    @action(detail=False, methods=['get'])
    def queue(self, request):
        """Get current waiting queue."""
        waiting = self.get_queryset().filter(
            patient_still_waiting=True
        ).order_by('patient_joined_at')
        
        serializer = self.get_serializer(waiting, many=True)
        return Response(serializer.data)


class ConsultationNoteViewSet(viewsets.ModelViewSet):
    """
    ViewSet for consultation notes (clinical documentation).
    """
    queryset = ConsultationNote.objects.select_related(
        'consultation__patient__user', 'consultation__provider', 'signed_by'
    )
    serializer_class = ConsultationNoteSerializer
    permission_classes = [IsAuthenticated, IsClinicalStaff]
    
    def get_queryset(self):
        """Filter notes by permissions."""
        user = self.request.user
        
        if user.is_staff:
            facilities = user.get_facilities()
            if facilities:
                return self.queryset.filter(consultation__facility__in=facilities)
            return self.queryset
        
        return self.queryset.none()
    
    def perform_create(self, serializer):
        """Set signed_by to current user and signed_at to now."""
        serializer.save(
            signed_by=self.request.user,
            signed_at=timezone.now()
        )


class VitalSignsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for vital signs management.
    """
    queryset = VitalSigns.objects.select_related('consultation')
    serializer_class = VitalSignsSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by permissions."""
        user = self.request.user
        
        if user.is_staff:
            facilities = user.get_facilities()
            if facilities:
                return self.queryset.filter(consultation__facility__in=facilities)
            return self.queryset
        
        # Patients can see their own vitals
        return self.queryset.filter(consultation__patient__user=user)


class ScreenShareViewSet(viewsets.ModelViewSet):
    """
    ViewSet for screen sharing sessions.
    """
    queryset = ScreenShare.objects.select_related('consultation', 'shared_by')
    serializer_class = ScreenShareSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter by permissions."""
        user = self.request.user
        
        if user.is_staff:
            return self.queryset
        
        # Patients can see screen shares from their consultations
        return self.queryset.filter(consultation__patient__user=user)
    
    def perform_create(self, serializer):
        """Set shared_by to current user."""
        serializer.save(shared_by=self.request.user)


class ConsultationPrescriptionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for consultation prescriptions.
    """
    queryset = ConsultationPrescription.objects.select_related('consultation')
    serializer_class = ConsultationPrescriptionSerializer
    permission_classes = [IsAuthenticated, IsClinicalStaff]
    
    def get_queryset(self):
        """Filter by permissions."""
        user = self.request.user
        
        if user.is_staff:
            facilities = user.get_facilities()
            if facilities:
                return self.queryset.filter(consultation__facility__in=facilities)
            return self.queryset
        
        return self.queryset.none()
