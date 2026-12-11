"""
URL configuration for prescriptions app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MedicationViewSet,
    PharmacyViewSet,
    PrescriptionViewSet,
    PrescriptionItemViewSet,
    PrescriptionRefillViewSet,
    MedicationAllergyViewSet
)

router = DefaultRouter()
router.register(r'medications', MedicationViewSet, basename='medication')
router.register(r'pharmacies', PharmacyViewSet, basename='pharmacy')
router.register(r'prescriptions', PrescriptionViewSet, basename='prescription')
router.register(r'prescription-items', PrescriptionItemViewSet, basename='prescription-item')
router.register(r'refills', PrescriptionRefillViewSet, basename='refill')
router.register(r'allergies', MedicationAllergyViewSet, basename='allergy')

urlpatterns = [
    path('', include(router.urls)),
]
