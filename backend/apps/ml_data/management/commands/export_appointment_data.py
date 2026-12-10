"""
Management command to export appointment data for ML training.

Usage:
    python manage.py export_appointment_data --start-date 2023-01-01 --end-date 2024-12-31 --output data/appointments.csv
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta
from apps.ml_data.collectors import AppointmentDataCollector
from apps.ml_data.models import DataExportJob


class Command(BaseCommand):
    help = 'Export appointment data for ML training'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--start-date',
            type=str,
            help='Start date (YYYY-MM-DD)',
            default=None,
        )
        parser.add_argument(
            '--end-date',
            type=str,
            help='End date (YYYY-MM-DD)',
            default=None,
        )
        parser.add_argument(
            '--output',
            type=str,
            help='Output file path',
            default='data/appointment_training_data.csv',
        )
        parser.add_argument(
            '--days',
            type=int,
            help='Number of days of history to export (alternative to date range)',
            default=None,
        )
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('=== Appointment Data Export ===\n'))
        
        # Parse dates
        if options['days']:
            end_date = timezone.now().date()
            start_date = end_date - timedelta(days=options['days'])
            self.stdout.write(f"Using last {options['days']} days of data")
        else:
            if options['start_date']:
                start_date = datetime.strptime(options['start_date'], '%Y-%m-%d').date()
            else:
                start_date = (timezone.now() - timedelta(days=365)).date()
            
            if options['end_date']:
                end_date = datetime.strptime(options['end_date'], '%Y-%m-%d').date()
            else:
                end_date = timezone.now().date()
        
        output_file = options['output']
        
        self.stdout.write(f"Date range: {start_date} to {end_date}")
        self.stdout.write(f"Output file: {output_file}\n")
        
        # Create export job record
        job = DataExportJob.objects.create(
            job_name=f"Appointment Export {start_date} to {end_date}",
            job_type='appointment_training_data',
            start_date=start_date,
            end_date=end_date,
            status='running',
            started_at=timezone.now(),
        )
        
        try:
            # Collect data
            self.stdout.write("Collecting appointment data...")
            collector = AppointmentDataCollector(start_date=start_date, end_date=end_date)
            
            # Get summary
            summary = collector.get_summary_statistics()
            
            self.stdout.write(self.style.SUCCESS('\nData Summary:'))
            for key, value in summary.items():
                self.stdout.write(f"  {key}: {value}")
            
            # Export to CSV
            self.stdout.write(f"\nExporting to {output_file}...")
            records_exported = collector.export_to_csv(output_file)
            
            # Update job
            job.status = 'completed'
            job.records_exported = records_exported
            job.export_file_path = output_file
            job.completed_at = timezone.now()
            job.save()
            
            self.stdout.write(self.style.SUCCESS(f'\nSuccessfully exported {records_exported} records!'))
            self.stdout.write(self.style.SUCCESS(f'File saved to: {output_file}'))
            
        except Exception as e:
            # Update job with error
            job.status = 'failed'
            job.error_message = str(e)
            job.save()
            
            self.stdout.write(self.style.ERROR(f'\nError during export: {e}'))
            raise
