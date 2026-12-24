from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema

from core.permissions import IsPharmacistOrAdmin
from .models import Medicine, PharmacySale
from .serializers import MedicineSerializer, PharmacySaleSerializer


def has_role(user, roles):
    return user.role in roles


class MedicineViewSet(viewsets.ViewSet):
    permission_classes = [IsPharmacistOrAdmin]

    def list(self, request):
        medicines = Medicine.objects.all()
        serializer = MedicineSerializer(medicines, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        medicine = get_object_or_404(Medicine, pk=pk)
        serializer = MedicineSerializer(medicine)
        return Response(serializer.data)

    def create(self, request):
        serializer = MedicineSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        medicine = get_object_or_404(Medicine, pk=pk)
        serializer = MedicineSerializer(medicine, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, pk=None):
        medicine = get_object_or_404(Medicine, pk=pk)
        serializer = MedicineSerializer(medicine, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        if not has_role(request.user, ["ADMIN"]):
            return Response(
                {"error": "Only admin can delete medicines."},
                status=status.HTTP_403_FORBIDDEN,
            )
        medicine = get_object_or_404(Medicine, pk=pk)
        medicine.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PharmacySaleViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=PharmacySaleSerializer,
        responses={200: PharmacySaleSerializer(many=True)},
        description="Retrieve a list of pharmacy sales.",
        summary="List pharmacy sales",
    )
    def list(self, request):
        if has_role(request.user, ["ADMIN", "PHARMACIST"]):
            sales = PharmacySale.objects.all()
        elif request.user.role == "PATIENT":
            sales = PharmacySale.objects.filter(
                prescription__appointment__patient__user=request.user
            )
        else:
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = PharmacySaleSerializer(sales, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        sale = get_object_or_404(PharmacySale, pk=pk)
        if not has_role(request.user, ["ADMIN", "PHARMACIST"]) and not (
            request.user.role == "PATIENT"
            and sale.prescription.appointment.patient.user == request.user
        ):
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = PharmacySaleSerializer(sale)
        return Response(serializer.data)

    def create(self, request):
        if not has_role(request.user, ["ADMIN", "PHARMACIST"]):
            return Response(
                {"error": "Only pharmacists and admins can record sales."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = PharmacySaleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        if not has_role(request.user, ["ADMIN", "PHARMACIST"]):
            return Response(
                {"error": "Only pharmacists and admins can update sales."},
                status=status.HTTP_403_FORBIDDEN,
            )
        sale = get_object_or_404(PharmacySale, pk=pk)
        serializer = PharmacySaleSerializer(sale, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        if not has_role(request.user, ["ADMIN"]):
            return Response(
                {"error": "Only admin can delete sales."},
                status=status.HTTP_403_FORBIDDEN,
            )
        sale = get_object_or_404(PharmacySale, pk=pk)
        sale.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
