from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, SensitiveOperationConfirmViewSet

router = DefaultRouter()
router.register(r'logs', AuditLogViewSet, basename='audit-log')
router.register(r'confirmations', SensitiveOperationConfirmViewSet, basename='sensitive-confirm')

urlpatterns = [
    path('', include(router.urls)),
]
