"""
ML Data Collection Models.

Tracks ML model training, predictions, and data collection activities.
"""
import uuid
from django.db import models
from django.contrib.postgres.fields import ArrayField
from apps.core.models import BaseModel


class MLModel(BaseModel):
    """
    Tracks trained ML models and their versions.
    """
    
    class ModelType(models.TextChoices):
        NO_SHOW_PREDICTION = 'no_show_prediction', 'No-Show Prediction'
        DIAGNOSIS_SUGGESTION = 'diagnosis_suggestion', 'Diagnosis Suggestion'
        RESOURCE_OPTIMIZATION = 'resource_optimization', 'Resource Optimization'
        READMISSION_RISK = 'readmission_risk', 'Readmission Risk'
        LENGTH_OF_STAY = 'length_of_stay', 'Length of Stay Prediction'
        DEMAND_FORECASTING = 'demand_forecasting', 'Demand Forecasting'
    
    class ModelStatus(models.TextChoices):
        TRAINING = 'training', 'Training'
        TRAINED = 'trained', 'Trained'
        DEPLOYED = 'deployed', 'Deployed'
        DEPRECATED = 'deprecated', 'Deprecated'
        FAILED = 'failed', 'Failed'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, help_text="Model name")
    model_type = models.CharField(
        max_length=50,
        choices=ModelType.choices,
        help_text="Type of ML model"
    )
    version = models.CharField(max_length=50, help_text="Model version")
    status = models.CharField(
        max_length=20,
        choices=ModelStatus.choices,
        default=ModelStatus.TRAINING
    )
    
    # Training data
    training_start_date = models.DateTimeField(null=True, blank=True)
    training_end_date = models.DateTimeField(null=True, blank=True)
    training_records_count = models.IntegerField(default=0)
    test_records_count = models.IntegerField(default=0)
    
    # Model performance metrics
    accuracy = models.FloatField(null=True, blank=True)
    precision = models.FloatField(null=True, blank=True)
    recall = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    auc_roc = models.FloatField(null=True, blank=True)
    
    # Model configuration
    hyperparameters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Model hyperparameters"
    )
    features_used = models.JSONField(
        default=list,
        blank=True,
        help_text="List of features used in training"
    )
    
    # Model file storage
    model_file_path = models.CharField(
        max_length=500,
        blank=True,
        help_text="Path to saved model file"
    )
    
    # Deployment
    deployed_at = models.DateTimeField(null=True, blank=True)
    deprecated_at = models.DateTimeField(null=True, blank=True)
    
    # Notes
    training_notes = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    
    class Meta:
        db_table = 'ml_data_model'
        verbose_name = 'ML Model'
        verbose_name_plural = 'ML Models'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['model_type', 'status']),
            models.Index(fields=['version', 'model_type']),
        ]
    
    def __str__(self):
        return f"{self.name} v{self.version} ({self.get_status_display()})"


class MLPrediction(models.Model):
    """
    Stores predictions made by ML models for auditing and analysis.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    model = models.ForeignKey(
        MLModel,
        on_delete=models.CASCADE,
        related_name='predictions'
    )
    
    # Prediction details
    prediction_timestamp = models.DateTimeField(auto_now_add=True)
    input_features = models.JSONField(help_text="Input features used for prediction")
    prediction_output = models.JSONField(help_text="Model prediction output")
    confidence_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Prediction confidence (0-1)"
    )
    
    # Actual outcome (for model evaluation)
    actual_outcome = models.JSONField(
        null=True,
        blank=True,
        help_text="Actual outcome if known"
    )
    outcome_recorded_at = models.DateTimeField(null=True, blank=True)
    
    # Reference to source entity (polymorphic)
    entity_type = models.CharField(
        max_length=50,
        blank=True,
        help_text="Type of entity (e.g., 'appointment', 'patient')"
    )
    entity_id = models.UUIDField(
        null=True,
        blank=True,
        help_text="ID of the entity"
    )
    
    class Meta:
        db_table = 'ml_data_prediction'
        verbose_name = 'ML Prediction'
        verbose_name_plural = 'ML Predictions'
        ordering = ['-prediction_timestamp']
        indexes = [
            models.Index(fields=['model', '-prediction_timestamp']),
            models.Index(fields=['entity_type', 'entity_id']),
        ]
    
    def __str__(self):
        return f"Prediction by {self.model.name} at {self.prediction_timestamp}"


class DataExportJob(BaseModel):
    """
    Tracks data export jobs for ML training.
    """
    
    class JobStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        RUNNING = 'running', 'Running'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job_name = models.CharField(max_length=200)
    job_type = models.CharField(
        max_length=50,
        help_text="Type of data being exported"
    )
    status = models.CharField(
        max_length=20,
        choices=JobStatus.choices,
        default=JobStatus.PENDING
    )
    
    # Export parameters
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    filters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional filters applied"
    )
    
    # Results
    records_exported = models.IntegerField(default=0)
    export_file_path = models.CharField(max_length=500, blank=True)
    
    # Timing
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Error handling
    error_message = models.TextField(blank=True)
    
    class Meta:
        db_table = 'ml_data_export_job'
        verbose_name = 'Data Export Job'
        verbose_name_plural = 'Data Export Jobs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.job_name} ({self.get_status_display()})"


class FeatureImportance(models.Model):
    """
    Stores feature importance scores for model interpretability.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    model = models.ForeignKey(
        MLModel,
        on_delete=models.CASCADE,
        related_name='feature_importances'
    )
    feature_name = models.CharField(max_length=200)
    importance_score = models.FloatField()
    rank = models.IntegerField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ml_data_feature_importance'
        verbose_name = 'Feature Importance'
        verbose_name_plural = 'Feature Importances'
        ordering = ['model', 'rank']
        unique_together = [['model', 'feature_name']]
    
    def __str__(self):
        return f"{self.feature_name}: {self.importance_score:.4f}"
