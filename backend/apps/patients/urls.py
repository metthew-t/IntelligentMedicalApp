"""
URL patterns for the patients app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PatientProfileViewSet, AllergyViewSet, MedicalHistoryViewSet,
    FamilyMemberViewSet, PatientDocumentViewSet, PortalActivityViewSet
)

router = DefaultRouter()
router.register(r'profiles', PatientProfileViewSet, basename='patient-profile')
router.register(r'allergies', AllergyViewSet, basename='allergy')
router.register(r'medical-history', MedicalHistoryViewSet, basename='medical-history')
router.register(r'family-members', FamilyMemberViewSet, basename='family-member')
router.register(r'documents', PatientDocumentViewSet, basename='patient-document')
router.register(r'portal-activity', PortalActivityViewSet, basename='portal-activity')

urlpatterns = [
    path('', include(router.urls)),
]
