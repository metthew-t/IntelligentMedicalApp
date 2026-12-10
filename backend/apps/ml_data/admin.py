"""
ML Data admin interface.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import MLModel, MLPrediction, DataExportJob, FeatureImportance


@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    """
    Admin interface for ML models.
    """
    list_display = [
        'name', 'model_type', 'version', 'status_badge',
        'f1_score_display', 'auc_roc_display', 'training_records_count',
        'deployed_badge', 'created_at'
    ]
    list_filter = ['model_type', 'status', 'created_at', 'deployed_at']
    search_fields = ['name', 'version', 'training_notes']
    readonly_fields = [
        'id', 'training_start_date', 'training_end_date',
        'deployed_at', 'deprecated_at', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'id', 'name', 'model_type', 'version', 'status', 'is_active'
            )
        }),
        ('Training Data', {
            'fields': (
                'training_start_date', 'training_end_date',
                'training_records_count', 'test_records_count'
            )
        }),
        ('Performance Metrics', {
            'fields': (
                'accuracy', 'precision', 'recall', 'f1_score', 'auc_roc'
            )
        }),
        ('Model Configuration', {
            'fields': (
                'hyperparameters', 'features_used', 'model_file_path'
            ),
            'classes': ('collapse',)
        }),
        ('Deployment', {
            'fields': ('deployed_at', 'deprecated_at')
        }),
        ('Notes', {
            'fields': ('training_notes', 'error_message'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'training': '#ffc107',  # yellow
            'trained': '#28a745',  # green
            'deployed': '#007bff',  # blue
            'deprecated': '#6c757d',  # gray
            'failed': '#dc3545',  # red
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def f1_score_display(self, obj):
        """Display F1 score."""
        if obj.f1_score is None:
            return '-'
        return f"{obj.f1_score:.4f}"
    f1_score_display.short_description = 'F1 Score'
    
    def auc_roc_display(self, obj):
        """Display AUC-ROC."""
        if obj.auc_roc is None:
            return '-'
        return f"{obj.auc_roc:.4f}"
    auc_roc_display.short_description = 'AUC-ROC'
    
    def deployed_badge(self, obj):
        """Display deployment status."""
        if obj.deployed_at:
            return format_html(
                '<span style="color: #007bff;">✓ Deployed</span>'
            )
        return format_html('<span style="color: #6c757d;">Not deployed</span>')
    deployed_badge.short_description = 'Deployment'


@admin.register(MLPrediction)
class MLPredictionAdmin(admin.ModelAdmin):
    """
    Admin interface for ML predictions.
    """
    list_display = [
        'model', 'entity_type', 'entity_id', 'confidence_score',
        'has_actual_outcome', 'prediction_timestamp'
    ]
    list_filter = ['model', 'entity_type', 'prediction_timestamp']
    search_fields = ['entity_id']
    readonly_fields = [
        'id', 'prediction_timestamp', 'outcome_recorded_at'
    ]
    
    fieldsets = (
        ('Prediction Info', {
            'fields': (
                'id', 'model', 'prediction_timestamp', 'entity_type', 'entity_id'
            )
        }),
        ('Input & Output', {
            'fields': ('input_features', 'prediction_output', 'confidence_score')
        }),
        ('Actual Outcome', {
            'fields': ('actual_outcome', 'outcome_recorded_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_actual_outcome(self, obj):
        """Check if actual outcome is recorded."""
        if obj.actual_outcome:
            return format_html('<span style="color: #28a745;">✓ Yes</span>')
        return format_html('<span style="color: #6c757d;">No</span>')
    has_actual_outcome.short_description = 'Outcome Recorded'


@admin.register(DataExportJob)
class DataExportJobAdmin(admin.ModelAdmin):
    """
    Admin interface for data export jobs.
    """
    list_display = [
        'job_name', 'job_type', 'status_badge', 'records_exported',
        'date_range', 'duration', 'created_at'
    ]
    list_filter = ['job_type', 'status', 'created_at']
    search_fields = ['job_name']
    readonly_fields = [
        'id', 'started_at', 'completed_at', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Job Information', {
            'fields': (
                'id', 'job_name', 'job_type', 'status', 'is_active'
            )
        }),
        ('Parameters', {
            'fields': ('start_date', 'end_date', 'filters')
        }),
        ('Results', {
            'fields': (
                'records_exported', 'export_file_path',
                'started_at', 'completed_at'
            )
        }),
        ('Error Info', {
            'fields': ('error_message',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'pending': '#6c757d',  # gray
            'running': '#ffc107',  # yellow
            'completed': '#28a745',  # green
            'failed': '#dc3545',  # red
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def date_range(self, obj):
        """Display date range."""
        if obj.start_date and obj.end_date:
            return f"{obj.start_date} to {obj.end_date}"
        return '-'
    date_range.short_description = 'Date Range'
    
    def duration(self, obj):
        """Calculate job duration."""
        if obj.started_at and obj.completed_at:
            duration = obj.completed_at - obj.started_at
            seconds = int(duration.total_seconds())
            if seconds < 60:
                return f"{seconds}s"
            minutes = seconds // 60
            seconds = seconds % 60
            return f"{minutes}m {seconds}s"
        return '-'
    duration.short_description = 'Duration'


@admin.register(FeatureImportance)
class FeatureImportanceAdmin(admin.ModelAdmin):
    """
    Admin interface for feature importance.
    """
    list_display = [
        'model', 'rank', 'feature_name', 'importance_bar', 'created_at'
    ]
    list_filter = ['model', 'created_at']
    search_fields = ['feature_name']
    readonly_fields = ['id', 'created_at']
    ordering = ['model', 'rank']
    
    def importance_bar(self, obj):
        """Display importance as visual bar."""
        width = int(obj.importance_score * 200)  # Scale to 200px max
        return format_html(
            '<div style="width: 200px; background-color: #e9ecef; border-radius: 3px;">'
            '<div style="width: {}px; background-color: #007bff; height: 20px; '
            'border-radius: 3px; text-align: center; color: white; font-size: 12px;">'
            '{:.4f}</div></div>',
            width,
            obj.importance_score
        )
    importance_bar.short_description = 'Importance'
