from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ScenicSpotViewSet, ContentVersionViewSet

router = DefaultRouter()
router.register(r'spots', ScenicSpotViewSet, basename='spot')
router.register(r'versions', ContentVersionViewSet, basename='version')

urlpatterns = [
    path('', include(router.urls)),
]
