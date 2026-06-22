from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ContentI18nViewSet

router = DefaultRouter()
router.register(r'contents', ContentI18nViewSet, basename='i18n-content')

urlpatterns = [
    path('', include(router.urls)),
]
