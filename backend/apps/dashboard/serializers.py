"""
Dashboard serializers.
"""
from rest_framework import serializers
from .models import DashboardCache, DashboardAlert, DashboardWidget


class DashboardCacheSerializer(serializers.ModelSerializer):
    """Serializer for dashboard cache."""
    
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = DashboardCache
        fields = [
            'id', 'facility', 'facility_name', 'period', 'metrics',
            'generated_at', 'expires_at', 'is_expired', 'is_active'
        ]
        read_only_fields = ['id', 'generated_at']


class DashboardAlertSerializer(serializers.ModelSerializer):
    """Serializer for dashboard alerts."""
    
    facility_name = serializers.CharField(source='facility.name', read_only=True, allow_null=True)
    acknowledged_by_name = serializers.CharField(
        source='acknowledged_by.get_full_name',
        read_only=True,
        allow_null=True
    )
    
    class Meta:
        model = DashboardAlert
        fields = [
            'id', 'facility', 'facility_name', 'severity', 'category',
            'title', 'message', 'action_required', 'action_url',
            'acknowledged', 'acknowledged_by', 'acknowledged_by_name',
            'acknowledged_at', 'auto_resolve_at', 'created_at', 'is_active'
        ]
        read_only_fields = ['id', 'acknowledged_by', 'acknowledged_at', 'created_at']


class DashboardAlertAcknowledgeSerializer(serializers.Serializer):
    """Serializer for acknowledging alerts."""
    
    alert_id = serializers.UUIDField()
    
    def validate_alert_id(self, value):
        """Validate alert exists."""
        if not DashboardAlert.objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError("Alert not found or inactive")
        return value


class DashboardWidgetSerializer(serializers.ModelSerializer):
    """Serializer for dashboard widgets."""
    
    class Meta:
        model = DashboardWidget
        fields = [
            'id', 'user', 'widget_type', 'title', 'data_source',
            'filters', 'position_x', 'position_y', 'width', 'height',
            'refresh_interval', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class DashboardMetricsSerializer(serializers.Serializer):
    """Serializer for real-time dashboard metrics."""
    
    generated_at = serializers.DateTimeField()
    period = serializers.DictField()
    facility = serializers.CharField()
    appointments = serializers.DictField()
    appointment_trends = serializers.ListField()
    no_show_patterns = serializers.DictField()
    patients = serializers.DictField()
    ml_model = serializers.DictField()
    revenue = serializers.DictField()
