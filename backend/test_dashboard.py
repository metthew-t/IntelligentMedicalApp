"""
Quick test of dashboard analytics with real data.
"""
import os
import django
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.utils import timezone
from apps.dashboard.analytics import DashboardAnalytics
import json

# Test analytics with historical data (last 365 days)
print("=" * 60)
print("TESTING EXECUTIVE DASHBOARD WITH HISTORICAL DATA")
print("=" * 60)

start_date = timezone.now() - timedelta(days=365)
end_date = timezone.now()

analytics = DashboardAnalytics(
    facility=None,
    start_date=start_date,
    end_date=end_date
)

# Test 1: Appointment KPIs
print("\n1. APPOINTMENT KPIs (Last 365 Days):")
print("-" * 60)
kpis = analytics.get_appointment_kpis()
print(json.dumps(kpis, indent=2))

# Test 2: Patient KPIs
print("\n2. PATIENT KPIs (Last 365 Days):")
print("-" * 60)
patient_kpis = analytics.get_patient_kpis()
print(json.dumps(patient_kpis, indent=2))

# Test 3: ML Model Metrics
print("\n3. ML MODEL METRICS:")
print("-" * 60)
ml_metrics = analytics.get_ml_model_metrics()
print(json.dumps(ml_metrics, indent=2))

# Test 4: Revenue Impact
print("\n4. REVENUE IMPACT (Avg Cost: 500 ETB):")
print("-" * 60)
revenue = analytics.get_revenue_impact(avg_appointment_cost=500)
print(json.dumps(revenue, indent=2))

# Test 5: No-Show Patterns
print("\n5. NO-SHOW PATTERNS:")
print("-" * 60)
patterns = analytics.get_no_show_by_time()
print("By Hour of Day:")
for item in patterns['by_hour'][:10]:  # Show first 10 hours
    print(f"  {item['hour']:02d}:00 - {item['total']} appointments, {item['rate']}% no-show")

print("\nBy Day of Week:")
for item in patterns['by_weekday']:
    print(f"  {item['weekday']}: {item['total']} appointments, {item['rate']}% no-show")

# Test 6: Appointment Trends
print("\n6. APPOINTMENT TRENDS (Last 30 Days):")
print("-" * 60)
trends = analytics.get_appointment_trends(group_by='day', days=30)
print(f"Total days with data: {len(trends)}")
if trends:
    print("Sample data (first 5 days):")
    for item in trends[:5]:
        print(f"  {item['date']}: {item['total']} total, {item['no_show']} no-shows ({item['no_show_rate']}%)")

print("\n" + "=" * 60)
print("✅ DASHBOARD ANALYTICS TEST COMPLETE!")
print("=" * 60)
print(f"\nData analyzed from {start_date.date()} to {end_date.date()}")

