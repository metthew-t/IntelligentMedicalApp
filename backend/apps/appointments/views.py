"""
Appointment views with AI-powered smart scheduling.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q, Count, Avg
from datetime import datetime, timedelta, time
from apps.core.permissions import IsStaffUser, IsFacilityStaff
from .models import (
    AppointmentType,
    ProviderAvailability,
    Appointment,
    WaitlistEntry,
    SchedulingRule,
    AppointmentReminder
)
from .serializers import (
    AppointmentTypeSerializer,
    ProviderAvailabilitySerializer,
    AppointmentListSerializer,
    AppointmentDetailSerializer,
    AppointmentCreateSerializer,
    WaitlistEntrySerializer,
    SchedulingRuleSerializer,
    AppointmentReminderSerializer,
    AvailableSlotSerializer,
    SmartSchedulingSuggestionSerializer
)


class AppointmentTypeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing appointment types.
    """
    queryset = AppointmentType.objects.all()
    serializer_class = AppointmentTypeSerializer
    permission_classes = [IsAuthenticated, IsStaffUser]
    filterset_fields = ['is_active', 'can_be_scheduled_online', 'requires_preparation']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['name', 'priority_score', 'default_duration_minutes']
    ordering = ['name']


class ProviderAvailabilityViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing provider availability schedules.
    """
    queryset = ProviderAvailability.objects.select_related(
        'provider', 'facility'
    ).prefetch_related('appointment_types')
    serializer_class = ProviderAvailabilitySerializer
    permission_classes = [IsAuthenticated, IsFacilityStaff]
    filterset_fields = ['provider', 'facility', 'day_of_week', 'is_active']
    search_fields = ['provider__first_name', 'provider__last_name']
    ordering_fields = ['day_of_week', 'start_time', 'created_at']
    ordering = ['day_of_week', 'start_time']
    
    def get_queryset(self):
        """Filter by facility access."""
        user = self.request.user
        if user.is_superuser:
            return self.queryset
        
        # Filter by user's facilities
        user_facilities = user.user_roles.values_list('facility_id', flat=True)
        return self.queryset.filter(facility_id__in=user_facilities)
    
    @action(detail=False, methods=['get'])
    def by_provider(self, request):
        """Get availability for a specific provider."""
        provider_id = request.query_params.get('provider_id')
        if not provider_id:
            return Response(
                {'error': 'provider_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        availabilities = self.get_queryset().filter(
            provider_id=provider_id,
            is_active=True
        )
        serializer = self.get_serializer(availabilities, many=True)
        return Response(serializer.data)


class AppointmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing appointments with AI-powered features.
    """
    queryset = Appointment.objects.select_related(
        'patient', 'patient__user', 'provider', 'appointment_type',
        'facility', 'cancelled_by', 'created_by'
    )
    permission_classes = [IsAuthenticated]
    filterset_fields = [
        'patient', 'provider', 'facility', 'appointment_type',
        'status', 'appointment_date'
    ]
    search_fields = [
        'patient__user__first_name', 'patient__user__last_name',
        'provider__first_name', 'provider__last_name', 'chief_complaint'
    ]
    ordering_fields = ['appointment_date', 'start_time', 'created_at']
    ordering = ['appointment_date', 'start_time']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return AppointmentCreateSerializer
        elif self.action in ['retrieve', 'update', 'partial_update']:
            return AppointmentDetailSerializer
        return AppointmentListSerializer
    
    def get_queryset(self):
        """Filter appointments based on user role."""
        user = self.request.user
        queryset = self.queryset
        
        # Superuser sees everything
        if user.is_superuser:
            return queryset
        
        # Staff sees appointments in their facilities
        if hasattr(user, 'user_roles'):
            user_facilities = user.user_roles.values_list('facility_id', flat=True)
            queryset = queryset.filter(facility_id__in=user_facilities)
        
        # Patients see only their own appointments
        if hasattr(user, 'patient_profile'):
            queryset = queryset.filter(patient=user.patient_profile)
        
        # Providers see their own appointments
        elif user.user_roles.filter(role__code__in=['doctor', 'nurse']).exists():
            queryset = queryset.filter(provider=user)
        
        return queryset
    
    def perform_create(self, serializer):
        """Create appointment and trigger reminders."""
        serializer.save(created_by=self.request.user)
        
        # TODO: Trigger reminder scheduling
        # TODO: Check waitlist for cancellations
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming appointments."""
        today = timezone.now().date()
        appointments = self.get_queryset().filter(
            appointment_date__gte=today,
            status__in=['scheduled', 'confirmed']
        )
        
        serializer = self.get_serializer(appointments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's appointments."""
        today = timezone.now().date()
        appointments = self.get_queryset().filter(
            appointment_date=today
        ).exclude(status__in=['cancelled', 'no_show'])
        
        serializer = self.get_serializer(appointments, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm an appointment."""
        appointment = self.get_object()
        
        if appointment.status not in ['scheduled', 'confirmed']:
            return Response(
                {'error': 'Only scheduled appointments can be confirmed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'confirmed'
        appointment.confirmed_at = timezone.now()
        appointment.confirmed_by = request.data.get('method', 'manual')
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def check_in(self, request, pk=None):
        """Check in a patient for their appointment."""
        appointment = self.get_object()
        
        if appointment.status not in ['scheduled', 'confirmed']:
            return Response(
                {'error': 'Only scheduled/confirmed appointments can be checked in'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'checked_in'
        appointment.checked_in_at = timezone.now()
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start an appointment."""
        appointment = self.get_object()
        
        if appointment.status != 'checked_in':
            return Response(
                {'error': 'Only checked-in appointments can be started'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'in_progress'
        appointment.actual_start_time = timezone.now().time()
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Complete an appointment."""
        appointment = self.get_object()
        
        if appointment.status != 'in_progress':
            return Response(
                {'error': 'Only in-progress appointments can be completed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'completed'
        appointment.actual_end_time = timezone.now().time()
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an appointment."""
        appointment = self.get_object()
        
        if appointment.status in ['completed', 'cancelled', 'no_show']:
            return Response(
                {'error': 'Cannot cancel completed, cancelled, or no-show appointments'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'cancelled'
        appointment.cancelled_at = timezone.now()
        appointment.cancelled_by = request.user
        appointment.cancellation_reason = request.data.get('reason', '')
        appointment.save()
        
        # TODO: Notify waitlist
        # TODO: Send cancellation notification
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_no_show(self, request, pk=None):
        """Mark appointment as no-show."""
        appointment = self.get_object()
        
        if appointment.status not in ['scheduled', 'confirmed']:
            return Response(
                {'error': 'Only scheduled/confirmed appointments can be marked as no-show'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'no_show'
        appointment.save()
        
        # TODO: Update patient's no-show history
        # TODO: Recalculate no-show risk for future appointments
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def find_available_slots(self, request):
        """
        Find available appointment slots with AI optimization.
        
        Parameters:
        - appointment_type_id: UUID
        - facility_id: UUID (optional)
        - provider_id: UUID (optional)
        - start_date: Date
        - end_date: Date
        - preferred_times: List of time ranges (optional)
        """
        appointment_type_id = request.data.get('appointment_type_id')
        facility_id = request.data.get('facility_id')
        provider_id = request.data.get('provider_id')
        start_date_str = request.data.get('start_date')
        end_date_str = request.data.get('end_date')
        
        if not all([appointment_type_id, start_date_str, end_date_str]):
            return Response(
                {'error': 'appointment_type_id, start_date, and end_date are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get appointment type
        try:
            appointment_type = AppointmentType.objects.get(id=appointment_type_id)
        except AppointmentType.DoesNotExist:
            return Response(
                {'error': 'Appointment type not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Find available slots
        available_slots = self._find_slots(
            appointment_type=appointment_type,
            start_date=start_date,
            end_date=end_date,
            facility_id=facility_id,
            provider_id=provider_id
        )
        
        serializer = AvailableSlotSerializer(available_slots, many=True)
        return Response(serializer.data)
    
    def _find_slots(self, appointment_type, start_date, end_date, facility_id=None, provider_id=None):
        """
        Internal method to find available time slots.
        
        TODO: Implement sophisticated AI-based slot finding:
        - Consider provider workload
        - Predict no-shows and optimize overbooking
        - Balance appointment types throughout the day
        - Consider patient travel time and preferences
        - Apply scheduling rules
        """
        available_slots = []
        current_date = start_date
        
        while current_date <= end_date:
            day_of_week = current_date.weekday()
            
            # Get provider availabilities for this day
            availabilities = ProviderAvailability.objects.filter(
                day_of_week=day_of_week,
                effective_from__lte=current_date,
                is_active=True
            ).filter(
                Q(effective_until__isnull=True) | Q(effective_until__gte=current_date)
            )
            
            if facility_id:
                availabilities = availabilities.filter(facility_id=facility_id)
            
            if provider_id:
                availabilities = availabilities.filter(provider_id=provider_id)
            
            # Check each availability
            for availability in availabilities:
                # Check if provider handles this appointment type
                if not availability.appointment_types.filter(id=appointment_type.id).exists():
                    continue
                
                # Generate time slots
                current_time = availability.start_time
                slot_duration = timedelta(minutes=appointment_type.default_duration_minutes)
                
                while True:
                    # Calculate end time for this slot
                    slot_end_datetime = datetime.combine(current_date, current_time) + slot_duration
                    slot_end_time = slot_end_datetime.time()
                    
                    # Check if slot fits within availability
                    if slot_end_time > availability.end_time:
                        break
                    
                    # Check if slot is already booked
                    existing_appointments = Appointment.objects.filter(
                        provider=availability.provider,
                        appointment_date=current_date,
                        start_time__lt=slot_end_time,
                        end_time__gt=current_time,
                        status__in=['scheduled', 'confirmed', 'checked_in', 'in_progress']
                    ).count()
                    
                    # Check capacity
                    if existing_appointments < availability.max_appointments_per_slot:
                        # Calculate confidence score (simple version)
                        confidence = 1.0 - (availability.typical_no_show_rate * 0.5)
                        
                        available_slots.append({
                            'date': current_date,
                            'start_time': current_time,
                            'end_time': slot_end_time,
                            'provider_id': availability.provider.id,
                            'provider_name': availability.provider.get_full_name(),
                            'facility_id': availability.facility.id,
                            'facility_name': availability.facility.name,
                            'confidence_score': confidence
                        })
                    
                    # Move to next slot
                    next_slot_datetime = datetime.combine(current_date, current_time) + slot_duration
                    current_time = next_slot_datetime.time()
            
            current_date += timedelta(days=1)
        
        return available_slots
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get appointment statistics."""
        queryset = self.get_queryset()
        
        # Date range filter
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date:
            queryset = queryset.filter(appointment_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(appointment_date__lte=end_date)
        
        # Calculate statistics
        total = queryset.count()
        by_status = queryset.values('status').annotate(count=Count('id'))
        
        completed_count = queryset.filter(status='completed').count()
        no_show_count = queryset.filter(status='no_show').count()
        cancelled_count = queryset.filter(status='cancelled').count()
        
        no_show_rate = (no_show_count / total * 100) if total > 0 else 0
        completion_rate = (completed_count / total * 100) if total > 0 else 0
        
        avg_no_show_risk = queryset.aggregate(
            avg_risk=Avg('no_show_risk_score')
        )['avg_risk'] or 0
        
        return Response({
            'total_appointments': total,
            'by_status': list(by_status),
            'completed_count': completed_count,
            'no_show_count': no_show_count,
            'cancelled_count': cancelled_count,
            'no_show_rate': round(no_show_rate, 2),
            'completion_rate': round(completion_rate, 2),
            'avg_no_show_risk_score': round(avg_no_show_risk, 3)
        })


class WaitlistEntryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing appointment waitlist.
    """
    queryset = WaitlistEntry.objects.select_related(
        'patient', 'patient__user', 'appointment_type',
        'preferred_provider', 'facility', 'matched_appointment'
    )
    serializer_class = WaitlistEntrySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['patient', 'facility', 'status', 'priority']
    search_fields = ['patient__user__first_name', 'patient__user__last_name']
    ordering_fields = ['urgency_score', 'created_at']
    ordering = ['-urgency_score', 'created_at']
    
    def get_queryset(self):
        """Filter by facility access."""
        user = self.request.user
        queryset = self.queryset
        
        if user.is_superuser:
            return queryset
        
        # Patients see only their entries
        if hasattr(user, 'patient_profile'):
            return queryset.filter(patient=user.patient_profile)
        
        # Staff see entries in their facilities
        if hasattr(user, 'user_roles'):
            user_facilities = user.user_roles.values_list('facility_id', flat=True)
            return queryset.filter(facility_id__in=user_facilities)
        
        return queryset.none()
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active waitlist entries."""
        entries = self.get_queryset().filter(status='active')
        serializer = self.get_serializer(entries, many=True)
        return Response(serializer.data)


class SchedulingRuleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing scheduling rules.
    """
    queryset = SchedulingRule.objects.all()
    serializer_class = SchedulingRuleSerializer
    permission_classes = [IsAuthenticated, IsStaffUser]
    filterset_fields = ['rule_type', 'is_active', 'is_ml_optimized']
    search_fields = ['name', 'description']
    ordering_fields = ['priority_order', 'created_at']
    ordering = ['priority_order']


class AppointmentReminderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing appointment reminders (read-only).
    """
    queryset = AppointmentReminder.objects.select_related(
        'appointment', 'appointment__patient', 'appointment__provider'
    )
    serializer_class = AppointmentReminderSerializer
    permission_classes = [IsAuthenticated, IsStaffUser]
    filterset_fields = ['appointment', 'reminder_type', 'status']
    ordering_fields = ['scheduled_send_time', 'created_at']
    ordering = ['scheduled_send_time']
