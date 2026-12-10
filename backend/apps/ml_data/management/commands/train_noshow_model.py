"""
Management command to train no-show prediction model.

Usage:
    python manage.py train_noshow_model --data data/appointments.csv
    python manage.py train_noshow_model --days 365  # Use last 365 days
"""
import os
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import pandas as pd

from apps.ml_data.collectors import AppointmentDataCollector
from apps.ml_data.trainers import NoShowPredictor
from apps.ml_data.models import MLModel, FeatureImportance


class Command(BaseCommand):
    help = 'Train no-show prediction model'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--data',
            type=str,
            help='Path to training data CSV file',
            default=None,
        )
        parser.add_argument(
            '--days',
            type=int,
            help='Number of days of history to use (if --data not provided)',
            default=365,
        )
        parser.add_argument(
            '--output-dir',
            type=str,
            help='Directory to save trained model',
            default='ml_models/noshow',
        )
        parser.add_argument(
            '--test-size',
            type=float,
            help='Proportion of data for testing (0-1)',
            default=0.2,
        )
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=== No-Show Prediction Model Training ===\n'))
        
        # Load or collect data
        if options['data'] and os.path.exists(options['data']):
            self.stdout.write(f"Loading data from {options['data']}...")
            df = pd.read_csv(options['data'])
            self.stdout.write(f"Loaded {len(df)} records\n")
        else:
            self.stdout.write(f"Collecting data from last {options['days']} days...")
            end_date = timezone.now().date()
            start_date = end_date - timedelta(days=options['days'])
            
            collector = AppointmentDataCollector(start_date=start_date, end_date=end_date)
            df = collector.collect_appointment_features()
            
            self.stdout.write(f"Collected {len(df)} records\n")
        
        # Check if we have enough data
        if len(df) < 100:
            self.stdout.write(self.style.WARNING(
                f"Warning: Only {len(df)} records available. "
                "Need at least 100 for reliable training."
            ))
            if len(df) < 50:
                self.stdout.write(self.style.ERROR("Not enough data to train. Aborting."))
                return
        
        # Create ML model record
        ml_model = MLModel.objects.create(
            name='No-Show Prediction Model',
            model_type='no_show_prediction',
            version=f"v{timezone.now().strftime('%Y%m%d_%H%M%S')}",
            status='training',
            training_start_date=timezone.now(),
            training_records_count=int(len(df) * (1 - options['test_size'])),
            test_records_count=int(len(df) * options['test_size']),
        )
        
        try:
            # Train model
            self.stdout.write("Training model...")
            self.stdout.write(f"Test size: {options['test_size']}\n")
            
            trainer = NoShowPredictor(model_dir=options['output_dir'])
            results = trainer.train(df, test_size=options['test_size'])
            
            # Update model record
            ml_model.status = 'trained'
            ml_model.training_end_date = timezone.now()
            ml_model.accuracy = results['metrics'].get('accuracy')
            ml_model.precision = results['metrics'].get('precision')
            ml_model.recall = results['metrics'].get('recall')
            ml_model.f1_score = results['metrics'].get('f1_score')
            ml_model.auc_roc = results['metrics'].get('auc_roc')
            ml_model.hyperparameters = {
                'best_model': results['best_model'],
                'test_size': options['test_size'],
            }
            ml_model.features_used = list(results['feature_importances'].keys())
            ml_model.training_notes = f"Trained on {results['training_records']} records"
            ml_model.save()
            
            # Save feature importances
            for rank, (feature, importance) in enumerate(
                sorted(results['feature_importances'].items(), key=lambda x: x[1], reverse=True),
                1
            ):
                FeatureImportance.objects.create(
                    model=ml_model,
                    feature_name=feature,
                    importance_score=importance,
                    rank=rank
                )
            
            # Display results
            self.stdout.write(self.style.SUCCESS('\n=== Training Complete! ==='))
            self.stdout.write(f"\nModel: {results['best_model']}")
            self.stdout.write(f"Model ID: {ml_model.id}")
            self.stdout.write(f"\nPerformance Metrics:")
            self.stdout.write(f"  Accuracy:  {results['metrics']['accuracy']:.4f}")
            self.stdout.write(f"  Precision: {results['metrics']['precision']:.4f}")
            self.stdout.write(f"  Recall:    {results['metrics']['recall']:.4f}")
            self.stdout.write(f"  F1 Score:  {results['metrics']['f1_score']:.4f}")
            self.stdout.write(f"  AUC-ROC:   {results['metrics']['auc_roc']:.4f}")
            
            self.stdout.write(f"\nTop 5 Most Important Features:")
            for feature, importance in list(results['feature_importances'].items())[:5]:
                self.stdout.write(f"  {feature}: {importance:.4f}")
            
            self.stdout.write(self.style.SUCCESS(f"\nModel saved to database (ID: {ml_model.id})"))
            self.stdout.write(f"Model files saved to: {options['output_dir']}")
            
            # Suggest next steps
            self.stdout.write(self.style.SUCCESS('\n=== Next Steps ==='))
            self.stdout.write("1. Review model performance metrics")
            self.stdout.write("2. Test predictions on sample appointments")
            self.stdout.write("3. Deploy model to production if performance is acceptable")
            self.stdout.write(f"4. Update appointment creation to use model ID: {ml_model.id}")
            
        except Exception as e:
            # Update model with error
            ml_model.status = 'failed'
            ml_model.error_message = str(e)
            ml_model.save()
            
            self.stdout.write(self.style.ERROR(f'\nError during training: {e}'))
            raise
