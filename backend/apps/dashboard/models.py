"""
Dashboard models for caching and analytics.
"""
import uuid
from django.db import models
from django.utils import timezone
from apps.core.models import BaseModel


class DashboardCache(BaseModel):
    """
    Cache dashboard metrics for performance.
    Regenerated periodically via scheduled tasks.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(
        'organizations.Facility',
        on_delete=models.CASCADE,
        related_name='dashboard_caches',
        null=True,
        blank=True,
        help_text="Facility-specific cache, null for system-wide"
    )
    
    # Time range for metrics
    period = models.CharField(
        max_length=20,
        choices=[
            ('today', 'Today'),
            ('week', 'This Week'),
            ('month', 'This Month'),
            ('quarter', 'This Quarter'),
            ('year', 'This Year'),
        ],
        help_text="Time period for cached metrics"
    )
    
    # Cached metrics (JSON)
    metrics = models.JSONField(
        default=dict,
        help_text="Cached dashboard metrics"
    )
    
    # Metadata
    generated_at = models.DateTimeField(
        auto_now=True,
        help_text="When cache was last generated"
    )
    expires_at = models.DateTimeField(
        help_text="When cache should be regenerated"
    )
    
    class Meta:
        db_table = 'dashboard_cache'
        verbose_name = 'Dashboard Cache'
        verbose_name_plural = 'Dashboard Caches'
        unique_together = ['facility', 'period']
        indexes = [
            models.Index(fields=['facility', 'period']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        facility_str = f"{self.facility.name}" if self.facility else "System-wide"
        return f"{facility_str} - {self.period}"
    
    def is_expired(self):
        """Check if cache has expired."""
        return timezone.now() > self.expires_at
    
    def save(self, *args, **kwargs):
        """Set expiration time on save."""
        if not self.expires_at:
            # Default expiration based on period
            expiration_minutes = {
                'today': 5,     # Refresh every 5 minutes
                'week': 15,     # Refresh every 15 minutes
                'month': 60,    # Refresh every hour
                'quarter': 240, # Refresh every 4 hours
                'year': 1440,   # Refresh daily
            }
            minutes = expiration_minutes.get(self.period, 15)
            self.expires_at = timezone.now() + timezone.timedelta(minutes=minutes)
        
        super().save(*args, **kwargs)


class DashboardAlert(BaseModel):
    """
    System alerts for dashboard display.
    Critical issues requiring immediate attention.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(
        'organizations.Facility',
        on_delete=models.CASCADE,
        related_name='dashboard_alerts',
        null=True,
        blank=True,
        help_text="Facility-specific alert, null for system-wide"
    )
    
    # Alert details
    severity = models.CharField(
        max_length=20,
        choices=[
            ('critical', 'Critical'),
            ('warning', 'Warning'),
            ('info', 'Information'),
        ],
        default='info',
        help_text="Alert severity level"
    )
    category = models.CharField(
        max_length=50,
        choices=[
            ('appointments', 'Appointments'),
            ('revenue', 'Revenue'),
            ('capacity', 'Capacity'),
            ('ml_model', 'ML Model'),
            ('system', 'System'),
            ('security', 'Security'),
        ],
        help_text="Alert category"
    )
    title = models.CharField(
        max_length=255,
        help_text="Alert title"
    )
    message = models.TextField(
        help_text="Alert message"
    )
    
    # Action
    action_required = models.BooleanField(
        default=False,
        help_text="Requires immediate action"
    )
    action_url = models.CharField(
        max_length=255,
        blank=True,
        help_text="URL for action (admin page, report, etc.)"
    )
    
    # Status
    acknowledged = models.BooleanField(
        default=False,
        help_text="Alert has been acknowledged"
    )
    acknowledged_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acknowledged_alerts',
        help_text="User who acknowledged alert"
    )
    acknowledged_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When alert was acknowledged"
    )
    
    # Auto-resolution
    auto_resolve_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Automatically resolve alert at this time"
    )
    
    class Meta:
        db_table = 'dashboard_alert'
        verbose_name = 'Dashboard Alert'
        verbose_name_plural = 'Dashboard Alerts'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['facility', 'severity', 'is_active']),
            models.Index(fields=['acknowledged', 'is_active']),
            models.Index(fields=['category']),
        ]
    
    def __str__(self):
        return f"[{self.severity.upper()}] {self.title}"
    
    def acknowledge(self, user):
        """Mark alert as acknowledged."""
        self.acknowledged = True
        self.acknowledged_by = user
        self.acknowledged_at = timezone.now()
        self.save(update_fields=['acknowledged', 'acknowledged_by', 'acknowledged_at'])


class DashboardWidget(BaseModel):
    """
    User-customizable dashboard widgets.
    Allows users to personalize their dashboard view.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='dashboard_widgets',
        help_text="Widget owner"
    )
    
    # Widget configuration
    widget_type = models.CharField(
        max_length=50,
        choices=[
            ('kpi_card', 'KPI Card'),
            ('line_chart', 'Line Chart'),
            ('bar_chart', 'Bar Chart'),
            ('pie_chart', 'Pie Chart'),
            ('table', 'Data Table'),
            ('map', 'Geographic Map'),
            ('calendar', 'Calendar View'),
            ('alert_list', 'Alert List'),
        ],
        help_text="Type of widget"
    )
    title = models.CharField(
        max_length=255,
        help_text="Widget title"
    )
    
    # Data source
    data_source = models.CharField(
        max_length=100,
        help_text="API endpoint or data source identifier"
    )
    filters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Widget-specific filters"
    )
    
    # Layout
    position_x = models.IntegerField(
        default=0,
        help_text="X position in grid (0-based)"
    )
    position_y = models.IntegerField(
        default=0,
        help_text="Y position in grid (0-based)"
    )
    width = models.IntegerField(
        default=4,
        help_text="Widget width in grid units (1-12)"
    )
    height = models.IntegerField(
        default=3,
        help_text="Widget height in grid units"
    )
    
    # Refresh settings
    refresh_interval = models.IntegerField(
        default=60,
        help_text="Refresh interval in seconds (0 = manual only)"
    )
    
    class Meta:
        db_table = 'dashboard_widget'
        verbose_name = 'Dashboard Widget'
        verbose_name_plural = 'Dashboard Widgets'
        ordering = ['user', 'position_y', 'position_x']
        indexes = [
            models.Index(fields=['user', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.title}"
