from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MediaCategoryViewSet, MediaAssetViewSet

router = DefaultRouter()
router.register(r'categories', MediaCategoryViewSet, basename='media-category')
router.register(r'assets', MediaAssetViewSet, basename='media-asset')

urlpatterns = [
    path('', include(router.urls)),
]
