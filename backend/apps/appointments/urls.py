"""
Appointment URL configuration with AI-powered scheduling.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AppointmentTypeViewSet,
    ProviderAvailabilityViewSet,
    AppointmentViewSet,
    WaitlistEntryViewSet,
    SchedulingRuleViewSet,
    AppointmentReminderViewSet
)

router = DefaultRouter()
router.register(r'types', AppointmentTypeViewSet, basename='appointment-type')
router.register(r'availability', ProviderAvailabilityViewSet, basename='provider-availability')
router.register(r'appointments', AppointmentViewSet, basename='appointment')
router.register(r'waitlist', WaitlistEntryViewSet, basename='waitlist')
router.register(r'rules', SchedulingRuleViewSet, basename='scheduling-rule')
router.register(r'reminders', AppointmentReminderViewSet, basename='appointment-reminder')

urlpatterns = [
    path('', include(router.urls)),
]
