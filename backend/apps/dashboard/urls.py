"""
Dashboard URL configuration.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import DashboardViewSet, DashboardAlertViewSet, DashboardWidgetViewSet

router = DefaultRouter()
router.register(r'metrics', DashboardViewSet, basename='dashboard-metrics')
router.register(r'alerts', DashboardAlertViewSet, basename='dashboard-alerts')
router.register(r'widgets', DashboardWidgetViewSet, basename='dashboard-widgets')

urlpatterns = [
    path('', include(router.urls)),
]
