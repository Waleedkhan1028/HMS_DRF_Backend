from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MedicineViewSet, PharmacySaleViewSet

router = DefaultRouter()
router.register('medicines', MedicineViewSet, basename='medicines')
router.register('sales', PharmacySaleViewSet, basename='sales')

urlpatterns = [
    path('', include(router.urls)),
]
