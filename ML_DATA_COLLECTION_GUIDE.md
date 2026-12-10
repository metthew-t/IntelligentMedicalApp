# 🤖 ML Data Collection & Training Guide

## Overview

This guide explains the ML data collection infrastructure built for the Hospital Management System. It covers data collection, feature engineering, model training, and deployment.

---

## 📦 What Was Built

### 1. ML Data App Structure
```
backend/apps/ml_data/
├── models.py              # 4 models for tracking ML activities
├── admin.py               # Django admin interfaces  
├── collectors/
│   ├── __init__.py
│   └── appointment_collector.py  # Collects appointment data with features
├── trainers/
│   ├── __init__.py
│   └── noshow_trainer.py        # Trains no-show prediction model
└── management/commands/
    ├── export_appointment_data.py  # Export data to CSV
    └── train_noshow_model.py       # Train ML model
```

### 2. Database Models

#### MLModel
Tracks trained ML models with:
- Model type (no_show_prediction, diagnosis_suggestion, etc.)
- Version and status (training, trained, deployed)
- Performance metrics (accuracy, precision, recall, F1, AUC-ROC)
- Hyperparameters and features used
- Deployment information

#### MLPrediction
Stores individual predictions for auditing:
- Input features used
- Prediction output
- Confidence score
- Actual outcome (for evaluation)
- Reference to source entity

####  DataExportJob
Tracks data export operations:
- Job type and status
- Date range and filters
- Records exported
- File path and timing

#### FeatureImportance
Stores feature importance scores:
- Feature name and rank
- Importance score
- Associated model

---

## 🔄 Data Collection Workflow

### Step 1: Export Appointment Data

**Command:**
```bash
# Export last 365 days
py backend/manage.py export_appointment_data --days 365 --output data/appointments.csv

# Export specific date range
py backend/manage.py export_appointment_data \
    --start-date 2023-01-01 \
    --end-date 2024-12-31 \
    --output data/appointments_2023_2024.csv
```

**What it does:**
- Collects appointments from specified date range
- Engineers 30+ features per appointment
- Exports to CSV for ML training
- Creates DataExportJob record for tracking

**Features Collected (30+):**

**Time Features:**
- day_of_week (0-6, Monday=0)
- day_of_month (1-31)
- month (1-12)
- is_weekend (0/1)
- hour_of_day (0-23)
- is_morning, is_afternoon, is_evening (0/1)
- lead_time_days (days between creation and appointment)

**Appointment Features:**
- appointment_duration_minutes
- appointment_priority_score
- requires_preparation (0/1)

**Patient Demographics:**
- patient_age
- patient_gender (1=male, 0=female)

**Patient History Metrics:**
- total_past_appointments
- past_completed
- past_no_shows
- past_cancellations
- past_no_show_rate
- past_cancellation_rate
- days_since_last_appointment
- is_new_patient (0/1)

**Provider Features:**
- provider_avg_running_late (minutes)

**Communication Features:**
- reminder_sent (0/1)
- confirmation_requested (0/1)
- confirmed (0/1)
- days_between_reminder_and_appointment

**AI Features:**
- predicted_no_show_risk (from previous model if available)

**Target Variables:**
- actual_outcome (completed/no_show/cancelled)
- no_show (0/1) - Binary target for ML
- cancelled (0/1)
- completed (0/1)

---

## 🎯 Model Training Workflow

### Step 2: Train No-Show Prediction Model

**Command:**
```bash
# Train using exported CSV
py backend/manage.py train_noshow_model --data data/appointments.csv

# Train using last 365 days (auto-collect)
py backend/manage.py train_noshow_model --days 365

# Custom test size
py backend/manage.py train_noshow_model --days 365 --test-size 0.3
```

**What it does:**
1. Loads or collects training data
2. Prepares features (handles missing values)
3. Splits into training and test sets (default 80/20)
4. Scales features using StandardScaler
5. Trains multiple models:
   - Logistic Regression (baseline)
   - Random Forest (ensemble)
   - Gradient Boosting (advanced)
6. Evaluates each model on test set
7. Selects best model based on F1 score
8. Saves model to disk
9. Creates MLModel record in database
10. Stores feature importances

**Output:**
```
Training no-show prediction model on 5000 records...
Training set: 4000 records
Test set: 1000 records
No-show rate in training: 15.2%
No-show rate in test: 15.1%

Training Logistic Regression...
  Accuracy:  0.8245
  Precision: 0.6523
  Recall:    0.5832
  F1 Score:  0.6159
  AUC-ROC:   0.7891

Training Random Forest...
  Accuracy:  0.8512
  Precision: 0.7245
  Recall:    0.6734
  F1 Score:  0.6980
  AUC-ROC:   0.8523

Training Gradient Boosting...
  Accuracy:  0.8567
  Precision: 0.7312
  Recall:    0.6889
  F1 Score:  0.7094
  AUC-ROC:   0.8678

Best model: Gradient Boosting
F1 Score: 0.7094

Top 10 Most Important Features:
  1. past_no_show_rate: 0.2456
  2. lead_time_days: 0.1823
  3. is_new_patient: 0.1245
  4. confirmed: 0.0987
  5. days_since_last_appointment: 0.0756
  6. patient_age: 0.0623
  7. hour_of_day: 0.0512
  8. is_weekend: 0.0445
  9. appointment_duration_minutes: 0.0389
  10. reminder_sent: 0.0334

Model saved to: ml_models/noshow/noshow_model_20261210_052800.pkl
Metrics saved to: ml_models/noshow/noshow_model_20261210_052800_metrics.json
Model saved to database (ID: uuid-here)
```

---

## 📊 Model Performance Metrics

### Understanding the Metrics:

**Accuracy:** Overall correctness (how many predictions were correct)
- Good: > 0.80
- Excellent: > 0.90

**Precision:** When model predicts no-show, how often is it correct?
- Good: > 0.70
- Excellent: > 0.85

**Recall:** Of all actual no-shows, how many did we catch?
- Good: > 0.60
- Excellent: > 0.80

**F1 Score:** Harmonic mean of precision and recall (balanced metric)
- Good: > 0.65
- Excellent: > 0.80

**AUC-ROC:** Area Under ROC Curve (discrimination ability)
- Good: > 0.75
- Excellent: > 0.90

### Trade-offs:
- **High Precision, Low Recall:** Few false alarms, but miss some no-shows
- **High Recall, Low Precision:** Catch most no-shows, but many false alarms
- **Balanced F1:** Good compromise for most use cases

---

## 🚀 Using the Model in Production

### Method 1: Use Existing No-Show Risk Calculation

The appointment serializer already includes basic no-show risk calculation. To upgrade to ML-based prediction:

```python
# In appointments/views.py or serializers.py
from apps.ml_data.trainers import NoShowPredictor

# Load latest model
predictor = NoShowPredictor()
predictor.load_model('noshow_model_20261210_052800.pkl')

# Prepare features for new appointment
features = {
    'day_of_week': appointment.appointment_date.weekday(),
    'hour_of_day': appointment.start_time.hour,
    'lead_time_days': (appointment.appointment_date - timezone.now().date()).days,
    'patient_age': calculate_age(patient.date_of_birth),
    'past_no_show_rate': get_patient_no_show_rate(patient),
    # ... other features
}

# Predict
no_show_probability = predictor.predict_single(features)

# Store prediction
appointment.no_show_risk_score = no_show_probability
appointment.save()
```

### Method 2: Batch Prediction API (Future Enhancement)

Create an API endpoint for bulk predictions:

```python
# POST /api/v1/ml/predict/no-show/
{
  "appointment_ids": ["uuid1", "uuid2", "uuid3"]
}

# Response:
{
  "predictions": [
    {"appointment_id": "uuid1", "no_show_risk": 0.23, "confidence": 0.87},
    {"appointment_id": "uuid2", "no_show_risk": 0.67, "confidence": 0.92},
    {"appointment_id": "uuid3", "no_show_risk": 0.15, "confidence": 0.89}
  ]
}
```

---

## 📈 Monitoring Model Performance

### Track Prediction Accuracy

Create a periodic task (Celery) to compare predictions with actual outcomes:

```python
from apps.ml_data.models import MLPrediction
from apps.appointments.models import Appointment

def evaluate_predictions():
    # Get predictions from last month with actual outcomes
    predictions = MLPrediction.objects.filter(
        prediction_timestamp__gte=last_month,
        actual_outcome__isnull=False
    )
    
    # Calculate metrics
    for pred in predictions:
        predicted_class = 1 if pred.prediction_output['probability'] > 0.5 else 0
        actual_class = 1 if pred.actual_outcome['no_show'] else 0
        # Compare and aggregate...
```

### Model Drift Detection

Monitor these indicators:
- Prediction accuracy declining over time
- Feature distributions changing
- No-show rates changing significantly

**When to retrain:**
- Every 3-6 months (regular schedule)
- When accuracy drops > 5%
- After significant system changes
- When new patterns emerge

---

## 🛠️ Advanced Features (Future Enhancements)

### 1. Real-Time Feature Updates
```python
# Update patient history after each appointment
def update_patient_features(patient, appointment):
    # Recalculate no-show rate
    # Update days_since_last_appointment
    # Increment appointment counts
    pass
```

### 2. A/B Testing Framework
```python
# Test new model vs. current model
def ab_test_models(appointment, model_a, model_b):
    # Randomly assign to A or B
    # Track which model is used
    # Compare performance after outcomes known
    pass
```

### 3. Explainable AI
```python
# Show why a prediction was made
def explain_prediction(appointment, prediction):
    # Return top contributing features
    # E.g., "High risk because: 2 past no-shows, 
    # long lead time, not confirmed"
    pass
```

### 4. Intervention Recommendations
```python
# Suggest actions based on risk
if no_show_risk > 0.7:
    recommendations = [
        "Send additional reminder",
        "Call patient to confirm",
        "Offer earlier slot if available"
    ]
```

---

## 📝 Data Collection Best Practices

### 1. Data Quality
- **Missing Data:** Handle gracefully with median/mode imputation
- **Outliers:** Cap extreme values or investigate
- **Data Consistency:** Validate before training

### 2. Feature Engineering
- **Domain Knowledge:** Use healthcare expertise
- **Temporal Features:** Time of day, day of week, season
- **Interaction Features:** Combine features (e.g., age × history)
- **Rolling Statistics:** 30-day patterns, trends

### 3. Training Data Selection
- **Minimum Records:** 500+ for basic model, 2000+ for good model
- **Balanced Classes:** Oversample minority class if needed
- **Time-Based Split:** Test on most recent data
- **Representative Sample:** Cover all facilities, patient types

### 4. Model Validation
- **Cross-Validation:** 5-fold CV for robust estimates
- **Hold-Out Test Set:** Never used in training
- **Temporal Validation:** Test on future data
- **Stratified Sampling:** Maintain class distribution

---

## 🎓 Training Data Requirements

### Minimum Data for Training:

| Model Quality | Min Records | Recommended Records | Training Time |
|---------------|-------------|---------------------|---------------|
| **Prototype** | 100 | 500 | 1-2 minutes |
| **Basic** | 500 | 1,000 | 2-5 minutes |
| **Good** | 1,000 | 2,500 | 5-10 minutes |
| **Excellent** | 2,500 | 5,000+ | 10-20 minutes |
| **Production** | 5,000 | 10,000+ | 20-30 minutes |

### Data Collection Timeline:

For a hospital seeing 100 appointments/day:
- **1 month** = 3,000 appointments → Basic model
- **3 months** = 9,000 appointments → Good model
- **6 months** = 18,000 appointments → Excellent model
- **1 year** = 36,000 appointments → Production-ready model

---

## 🐛 Troubleshooting

### Issue: "Not enough data to train"
**Solution:** Need at least 100 records. Wait for more appointments or use mock mode.

### Issue: "scikit-learn not installed"
**Solution:** Install ML dependencies:
```bash
# Install Visual Studio Build Tools first (Windows)
# Then:
pip install scikit-learn pandas numpy joblib
```

### Issue: "Model performance is poor (F1 < 0.50)"
**Possible Causes:**
- Not enough training data
- Features not predictive
- Class imbalance too severe
- Data quality issues

**Solutions:**
- Collect more data (aim for 2000+ records)
- Engineer better features
- Try different algorithms
- Balance classes with SMOTE

### Issue: "Model overfitting (train accuracy >> test accuracy)"
**Solutions:**
- Reduce model complexity (max_depth, n_estimators)
- Increase regularization
- Collect more diverse data
- Use cross-validation

---

## 📚 Next Steps

### Immediate (After Training First Model):
1. ✅ Review model performance metrics
2. ✅ Test predictions on sample appointments
3. ✅ Integrate with appointment creation workflow
4. ✅ Set up monitoring dashboard

### Short Term (Next 2-4 Weeks):
1. 📊 Collect more training data
2. 🔄 Retrain with larger dataset
3. 🎯 Fine-tune hyperparameters
4. 📱 Add prediction API endpoints

### Long Term (1-3 Months):
1. 🤖 Build additional ML models:
   - Diagnosis suggestion
   - Length of stay prediction
   - Readmission risk
   - Resource demand forecasting
2. 📈 Implement A/B testing
3. 🔍 Add explainable AI features
4. 🚀 Deploy to production with monitoring

---

## 🎯 Success Metrics

### Technical Metrics:
- ✅ F1 Score > 0.65
- ✅ AUC-ROC > 0.75
- ✅ Precision > 0.70
- ✅ Model training time < 30 min

### Business Metrics:
- 📉 Reduce no-show rate by 30-40%
- 📈 Increase appointment utilization by 20%
- 💰 Save 100+ hours/month in scheduling
- 🎯 Improve patient satisfaction scores

---

**Created:** December 10, 2026  
**Status:** Infrastructure Complete, Ready for Data Collection  
**Next Action:** Export data and train first model once appointments exist  
