from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PublishRecordViewSet

router = DefaultRouter()
router.register(r'records', PublishRecordViewSet, basename='publish-record')

urlpatterns = [
    path('', include(router.urls)),
]
