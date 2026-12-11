from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LabTestViewSet, LabReportViewSet

router = DefaultRouter()
router.register('tests', LabTestViewSet, basename='tests')
router.register('reports', LabReportViewSet, basename='reports')

urlpatterns = [
    path('', include(router.urls)),
]
