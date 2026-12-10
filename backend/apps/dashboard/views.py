"""
Dashboard views and API endpoints.
"""
from datetime import datetime, timedelta
from django.db.models import Q, Count
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter

from apps.core.permissions import IsSystemAdmin, IsHospitalAdmin
from .models import DashboardCache, DashboardAlert, DashboardWidget
from .serializers import (
    DashboardCacheSerializer,
    DashboardAlertSerializer,
    DashboardAlertAcknowledgeSerializer,
    DashboardWidgetSerializer,
    DashboardMetricsSerializer,
)
from .analytics import DashboardAnalytics


class DashboardViewSet(viewsets.ViewSet):
    """
    ViewSet for executive dashboard metrics.
    
    Provides real-time analytics, KPIs, and monitoring data.
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get complete dashboard metrics",
        description="Retrieve all dashboard metrics including appointments, patients, ML model, and revenue",
        parameters=[
            OpenApiParameter('facility_id', str, description='Filter by facility UUID'),
            OpenApiParameter('start_date', str, description='Start date (YYYY-MM-DD)'),
            OpenApiParameter('end_date', str, description='End date (YYYY-MM-DD)'),
            OpenApiParameter('period', str, description='Predefined period: today, week, month, quarter, year'),
        ],
        responses={200: DashboardMetricsSerializer}
    )
    @action(detail=False, methods=['get'])
    def metrics(self, request):
        """Get complete dashboard metrics."""
        # Parse parameters
        facility_id = request.query_params.get('facility_id')
        period = request.query_params.get('period', 'today')
        
        # Determine date range
        now = timezone.now()
        if period == 'today':
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == 'week':
            start_date = now - timedelta(days=now.weekday())  # Start of week (Monday)
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == 'month':
            start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == 'quarter':
            quarter_start_month = ((now.month - 1) // 3) * 3 + 1
            start_date = now.replace(month=quarter_start_month, day=1, hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == 'year':
            start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        else:
            # Custom date range
            start_str = request.query_params.get('start_date')
            end_str = request.query_params.get('end_date')
            
            if start_str:
                start_date = datetime.strptime(start_str, '%Y-%m-%d')
                start_date = timezone.make_aware(start_date)
            else:
                start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            
            if end_str:
                end_date = datetime.strptime(end_str, '%Y-%m-%d')
                end_date = timezone.make_aware(end_date).replace(hour=23, minute=59, second=59, microsecond=999999)
            else:
                end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Get facility
        facility = None
        if facility_id:
            from apps.organizations.models import Facility
            try:
                facility = Facility.objects.get(id=facility_id, is_active=True)
            except Facility.DoesNotExist:
                return Response(
                    {'error': 'Facility not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Check cache first (for performance)
        cache_key = f"{facility_id or 'all'}_{period}"
        try:
            cache = DashboardCache.objects.get(
                facility=facility,
                period=period,
                is_active=True
            )
            if not cache.is_expired():
                return Response(cache.metrics)
        except DashboardCache.DoesNotExist:
            pass
        
        # Compute metrics
        analytics = DashboardAnalytics(
            facility=facility,
            start_date=start_date,
            end_date=end_date
        )
        
        metrics = analytics.get_complete_dashboard()
        
        # Cache results
        cache, created = DashboardCache.objects.update_or_create(
            facility=facility,
            period=period,
            defaults={
                'metrics': metrics,
                'expires_at': timezone.now() + timedelta(minutes=5),
            }
        )
        
        return Response(metrics)
    
    @extend_schema(
        summary="Get appointment KPIs",
        description="Get key performance indicators for appointments"
    )
    @action(detail=False, methods=['get'])
    def appointment_kpis(self, request):
        """Get appointment KPIs only."""
        facility_id = request.query_params.get('facility_id')
        facility = None
        
        if facility_id:
            from apps.organizations.models import Facility
            try:
                facility = Facility.objects.get(id=facility_id, is_active=True)
            except Facility.DoesNotExist:
                return Response(
                    {'error': 'Facility not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        analytics = DashboardAnalytics(facility=facility)
        kpis = analytics.get_appointment_kpis()
        
        return Response(kpis)
    
    @extend_schema(
        summary="Get appointment trends",
        description="Get time series data for appointment trends",
        parameters=[
            OpenApiParameter('days', int, description='Number of days to look back (default: 30)'),
            OpenApiParameter('group_by', str, description='Group by: day or hour (default: day)'),
        ]
    )
    @action(detail=False, methods=['get'])
    def appointment_trends(self, request):
        """Get appointment trends over time."""
        facility_id = request.query_params.get('facility_id')
        days = int(request.query_params.get('days', 30))
        group_by = request.query_params.get('group_by', 'day')
        
        facility = None
        if facility_id:
            from apps.organizations.models import Facility
            try:
                facility = Facility.objects.get(id=facility_id, is_active=True)
            except Facility.DoesNotExist:
                return Response(
                    {'error': 'Facility not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        analytics = DashboardAnalytics(facility=facility)
        trends = analytics.get_appointment_trends(group_by=group_by, days=days)
        
        return Response({
            'group_by': group_by,
            'days': days,
            'data': trends,
        })
    
    @extend_schema(
        summary="Get no-show patterns",
        description="Get no-show rates by time of day and day of week"
    )
    @action(detail=False, methods=['get'])
    def no_show_patterns(self, request):
        """Get no-show patterns by time."""
        facility_id = request.query_params.get('facility_id')
        
        facility = None
        if facility_id:
            from apps.organizations.models import Facility
            try:
                facility = Facility.objects.get(id=facility_id, is_active=True)
            except Facility.DoesNotExist:
                return Response(
                    {'error': 'Facility not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        analytics = DashboardAnalytics(facility=facility)
        patterns = analytics.get_no_show_by_time()
        
        return Response(patterns)
    
    @extend_schema(
        summary="Get ML model metrics",
        description="Get ML model performance and prediction statistics"
    )
    @action(detail=False, methods=['get'])
    def ml_metrics(self, request):
        """Get ML model metrics."""
        analytics = DashboardAnalytics()
        metrics = analytics.get_ml_model_metrics()
        
        return Response(metrics)
    
    @extend_schema(
        summary="Get revenue impact analysis",
        description="Calculate revenue impact of no-shows and cancellations",
        parameters=[
            OpenApiParameter('avg_cost', float, description='Average appointment cost (default: 500 ETB)'),
        ]
    )
    @action(detail=False, methods=['get'])
    def revenue_impact(self, request):
        """Get revenue impact analysis."""
        facility_id = request.query_params.get('facility_id')
        avg_cost = float(request.query_params.get('avg_cost', 500))
        
        facility = None
        if facility_id:
            from apps.organizations.models import Facility
            try:
                facility = Facility.objects.get(id=facility_id, is_active=True)
            except Facility.DoesNotExist:
                return Response(
                    {'error': 'Facility not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        analytics = DashboardAnalytics(facility=facility)
        revenue = analytics.get_revenue_impact(avg_appointment_cost=avg_cost)
        
        return Response(revenue)


class DashboardAlertViewSet(viewsets.ModelViewSet):
    """
    ViewSet for dashboard alerts.
    """
    queryset = DashboardAlert.objects.filter(is_active=True)
    serializer_class = DashboardAlertSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter alerts by user permissions."""
        user = self.request.user
        
        if user.has_role('system_admin'):
            # System admins see all alerts
            return self.queryset
        
        # Other users see alerts for their facilities
        facilities = user.get_facilities()
        return self.queryset.filter(
            Q(facility__in=facilities) | Q(facility__isnull=True)
        )
    
    @extend_schema(
        summary="Get active alerts",
        description="Get all active, unacknowledged alerts"
    )
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active, unacknowledged alerts."""
        alerts = self.get_queryset().filter(
            acknowledged=False
        ).order_by('-severity', '-created_at')
        
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Acknowledge alert",
        description="Mark an alert as acknowledged",
        request=DashboardAlertAcknowledgeSerializer
    )
    @action(detail=True, methods=['post'])
    def acknowledge(self, request, pk=None):
        """Acknowledge an alert."""
        alert = self.get_object()
        alert.acknowledge(request.user)
        
        serializer = self.get_serializer(alert)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Get alert statistics",
        description="Get summary statistics for alerts"
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get alert statistics."""
        qs = self.get_queryset()
        
        total = qs.count()
        by_severity = qs.values('severity').annotate(count=Count('id'))
        by_category = qs.values('category').annotate(count=Count('id'))
        unacknowledged = qs.filter(acknowledged=False).count()
        
        return Response({
            'total_alerts': total,
            'unacknowledged': unacknowledged,
            'by_severity': {item['severity']: item['count'] for item in by_severity},
            'by_category': {item['category']: item['count'] for item in by_category},
        })


class DashboardWidgetViewSet(viewsets.ModelViewSet):
    """
    ViewSet for user-customizable dashboard widgets.
    """
    queryset = DashboardWidget.objects.filter(is_active=True)
    serializer_class = DashboardWidgetSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter widgets by current user."""
        return self.queryset.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Set user on widget creation."""
        serializer.save(user=self.request.user)
    
    @extend_schema(
        summary="Get dashboard layout",
        description="Get all widgets for current user's dashboard"
    )
    @action(detail=False, methods=['get'])
    def layout(self, request):
        """Get complete dashboard layout."""
        widgets = self.get_queryset().order_by('position_y', 'position_x')
        serializer = self.get_serializer(widgets, many=True)
        
        return Response({
            'widgets': serializer.data,
            'grid_columns': 12,
            'grid_row_height': 100,
        })
    
    @extend_schema(
        summary="Update widget positions",
        description="Bulk update widget positions after drag-and-drop"
    )
    @action(detail=False, methods=['post'])
    def update_positions(self, request):
        """Update multiple widget positions."""
        widgets_data = request.data.get('widgets', [])
        
        for widget_data in widgets_data:
            widget_id = widget_data.get('id')
            try:
                widget = self.get_queryset().get(id=widget_id)
                widget.position_x = widget_data.get('position_x', widget.position_x)
                widget.position_y = widget_data.get('position_y', widget.position_y)
                widget.width = widget_data.get('width', widget.width)
                widget.height = widget_data.get('height', widget.height)
                widget.save(update_fields=['position_x', 'position_y', 'width', 'height'])
            except DashboardWidget.DoesNotExist:
                continue
        
        return Response({'message': 'Widget positions updated'})
