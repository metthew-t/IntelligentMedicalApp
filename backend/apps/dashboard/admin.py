"""
Dashboard admin configuration.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import DashboardCache, DashboardAlert, DashboardWidget


@admin.register(DashboardCache)
class DashboardCacheAdmin(admin.ModelAdmin):
    """Admin interface for dashboard cache."""
    
    list_display = [
        'id', 'facility_link', 'period', 'generated_badge',
        'expires_badge', 'is_active'
    ]
    list_filter = ['period', 'is_active', 'facility']
    search_fields = ['facility__name']
    readonly_fields = ['id', 'generated_at', 'is_expired_badge', 'metrics_display']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['id', 'facility', 'period', 'is_active']
        }),
        ('Cache Data', {
            'fields': ['metrics_display']
        }),
        ('Timestamps', {
            'fields': ['generated_at', 'expires_at', 'is_expired_badge']
        }),
    ]
    
    def facility_link(self, obj):
        """Display facility as link."""
        if obj.facility:
            return format_html(
                '<a href="/admin/organizations/facility/{}/change/">{}</a>',
                obj.facility.id,
                obj.facility.name
            )
        return format_html('<span style="color: #999;">System-wide</span>')
    facility_link.short_description = 'Facility'
    
    def generated_badge(self, obj):
        """Display generation time as badge."""
        time_ago = (timezone.now() - obj.generated_at).total_seconds() / 60
        if time_ago < 5:
            color = '#28a745'
            text = f'{int(time_ago)}m ago'
        elif time_ago < 30:
            color = '#ffc107'
            text = f'{int(time_ago)}m ago'
        else:
            color = '#dc3545'
            text = f'{int(time_ago)}m ago'
        
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            color, text
        )
    generated_badge.short_description = 'Generated'
    
    def expires_badge(self, obj):
        """Display expiration status."""
        from django.utils import timezone
        if obj.is_expired():
            return format_html(
                '<span style="background: #dc3545; color: white; padding: 3px 8px; '
                'border-radius: 3px; font-size: 11px;">EXPIRED</span>'
            )
        
        time_until = (obj.expires_at - timezone.now()).total_seconds() / 60
        return format_html(
            '<span style="background: #28a745; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}m remaining</span>',
            int(time_until)
        )
    expires_badge.short_description = 'Expires'
    
    def is_expired_badge(self, obj):
        """Display expired status in detail view."""
        if obj.is_expired():
            return format_html(
                '<span style="color: #dc3545; font-weight: bold;">YES - Cache Expired</span>'
            )
        return format_html('<span style="color: #28a745; font-weight: bold;">NO - Cache Valid</span>')
    is_expired_badge.short_description = 'Is Expired?'
    
    def metrics_display(self, obj):
        """Display metrics in formatted JSON."""
        import json
        metrics_json = json.dumps(obj.metrics, indent=2)
        return format_html('<pre style="background: #f5f5f5; padding: 10px;">{}</pre>', metrics_json)
    metrics_display.short_description = 'Cached Metrics'


@admin.register(DashboardAlert)
class DashboardAlertAdmin(admin.ModelAdmin):
    """Admin interface for dashboard alerts."""
    
    list_display = [
        'id', 'severity_badge', 'category_badge', 'title',
        'facility_link', 'acknowledged_badge', 'created_at'
    ]
    list_filter = ['severity', 'category', 'acknowledged', 'is_active', 'facility']
    search_fields = ['title', 'message', 'facility__name']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'acknowledged_at',
        'acknowledged_by_link'
    ]
    
    fieldsets = [
        ('Alert Information', {
            'fields': [
                'id', 'facility', 'severity', 'category',
                'title', 'message', 'is_active'
            ]
        }),
        ('Action', {
            'fields': ['action_required', 'action_url', 'auto_resolve_at']
        }),
        ('Acknowledgment', {
            'fields': [
                'acknowledged', 'acknowledged_by_link',
                'acknowledged_at'
            ]
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def severity_badge(self, obj):
        """Display severity as colored badge."""
        colors = {
            'critical': '#dc3545',
            'warning': '#ffc107',
            'info': '#17a2b8',
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px; font-weight: bold;">{}</span>',
            colors.get(obj.severity, '#999'),
            obj.severity.upper()
        )
    severity_badge.short_description = 'Severity'
    
    def category_badge(self, obj):
        """Display category as badge."""
        return format_html(
            '<span style="background: #6c757d; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            obj.category.replace('_', ' ').title()
        )
    category_badge.short_description = 'Category'
    
    def facility_link(self, obj):
        """Display facility as link."""
        if obj.facility:
            return format_html(
                '<a href="/admin/organizations/facility/{}/change/">{}</a>',
                obj.facility.id,
                obj.facility.name
            )
        return format_html('<span style="color: #999;">System-wide</span>')
    facility_link.short_description = 'Facility'
    
    def acknowledged_badge(self, obj):
        """Display acknowledgment status."""
        if obj.acknowledged:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 8px; '
                'border-radius: 3px; font-size: 11px;">✓ Acknowledged</span>'
            )
        return format_html(
            '<span style="background: #ffc107; color: black; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">⚠ Pending</span>'
        )
    acknowledged_badge.short_description = 'Status'
    
    def acknowledged_by_link(self, obj):
        """Display acknowledged by user as link."""
        if obj.acknowledged_by:
            return format_html(
                '<a href="/admin/accounts/user/{}/change/">{}</a>',
                obj.acknowledged_by.id,
                obj.acknowledged_by.get_full_name()
            )
        return format_html('<span style="color: #999;">Not acknowledged</span>')
    acknowledged_by_link.short_description = 'Acknowledged By'
    
    actions = ['mark_acknowledged', 'mark_unacknowledged']
    
    def mark_acknowledged(self, request, queryset):
        """Bulk action to mark alerts as acknowledged."""
        updated = queryset.update(
            acknowledged=True,
            acknowledged_by=request.user,
            acknowledged_at=timezone.now()
        )
        self.message_user(request, f'{updated} alerts marked as acknowledged.')
    mark_acknowledged.short_description = 'Mark selected as acknowledged'
    
    def mark_unacknowledged(self, request, queryset):
        """Bulk action to mark alerts as unacknowledged."""
        updated = queryset.update(
            acknowledged=False,
            acknowledged_by=None,
            acknowledged_at=None
        )
        self.message_user(request, f'{updated} alerts marked as unacknowledged.')
    mark_unacknowledged.short_description = 'Mark selected as unacknowledged'


@admin.register(DashboardWidget)
class DashboardWidgetAdmin(admin.ModelAdmin):
    """Admin interface for dashboard widgets."""
    
    list_display = [
        'id', 'user_link', 'widget_type_badge', 'title',
        'position_display', 'size_display', 'refresh_badge', 'is_active'
    ]
    list_filter = ['widget_type', 'is_active', 'user']
    search_fields = ['title', 'user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = [
        ('Basic Information', {
            'fields': ['id', 'user', 'widget_type', 'title', 'is_active']
        }),
        ('Data Source', {
            'fields': ['data_source', 'filters']
        }),
        ('Layout', {
            'fields': [
                ('position_x', 'position_y'),
                ('width', 'height'),
            ]
        }),
        ('Settings', {
            'fields': ['refresh_interval']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    
    def user_link(self, obj):
        """Display user as link."""
        return format_html(
            '<a href="/admin/accounts/user/{}/change/">{}</a>',
            obj.user.id,
            obj.user.get_full_name()
        )
    user_link.short_description = 'User'
    
    def widget_type_badge(self, obj):
        """Display widget type as badge."""
        return format_html(
            '<span style="background: #007bff; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            obj.widget_type.replace('_', ' ').title()
        )
    widget_type_badge.short_description = 'Type'
    
    def position_display(self, obj):
        """Display position."""
        return f"({obj.position_x}, {obj.position_y})"
    position_display.short_description = 'Position (X, Y)'
    
    def size_display(self, obj):
        """Display size."""
        return f"{obj.width} × {obj.height}"
    size_display.short_description = 'Size (W × H)'
    
    def refresh_badge(self, obj):
        """Display refresh interval."""
        if obj.refresh_interval == 0:
            return format_html(
                '<span style="background: #6c757d; color: white; padding: 3px 8px; '
                'border-radius: 3px; font-size: 11px;">Manual</span>'
            )
        return format_html(
            '<span style="background: #28a745; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-size: 11px;">{}s</span>',
            obj.refresh_interval
        )
    refresh_badge.short_description = 'Refresh'


# Import timezone for use in admin
from django.utils import timezone
