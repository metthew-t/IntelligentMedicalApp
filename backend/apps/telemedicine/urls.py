"""
Telemedicine URL configuration.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    VideoConsultationViewSet,
    VirtualWaitingRoomViewSet,
    ConsultationNoteViewSet,
    VitalSignsViewSet,
    ScreenShareViewSet,
    ConsultationPrescriptionViewSet
)

router = DefaultRouter()
router.register(r'consultations', VideoConsultationViewSet, basename='video-consultations')
router.register(r'waiting-room', VirtualWaitingRoomViewSet, basename='waiting-room')
router.register(r'notes', ConsultationNoteViewSet, basename='consultation-notes')
router.register(r'vital-signs', VitalSignsViewSet, basename='vital-signs')
router.register(r'screen-shares', ScreenShareViewSet, basename='screen-shares')
router.register(r'prescriptions', ConsultationPrescriptionViewSet, basename='consultation-prescriptions')

urlpatterns = [
    path('', include(router.urls)),
]
