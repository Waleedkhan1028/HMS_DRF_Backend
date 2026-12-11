from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Medicine, PharmacySale
from .serializers import MedicineSerializer, PharmacySaleSerializer
from drf_spectacular.utils import extend_schema


def has_role(user, roles):
    return user.role in roles


class MedicineViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        medicines = Medicine.objects.all()
        serializer = MedicineSerializer(medicines, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        medicine = get_object_or_404(Medicine, pk=pk)
        serializer = MedicineSerializer(medicine)
        return Response(serializer.data)

    def create(self, request):
        if not has_role(request.user, ["ADMIN", "DOCTOR"]):
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = MedicineSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        if not has_role(request.user, ["ADMIN", "DOCTOR"]):
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        medicine = get_object_or_404(Medicine, pk=pk)
        serializer = MedicineSerializer(medicine, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def partial_update(self, request, pk=None):
        if not has_role(request.user, ["ADMIN", "DOCTOR"]):
            return Response(
                {"error": "Permission denied"},
                status=status.HTTP_403_FORBIDDEN
            )

        medicine = get_object_or_404(Medicine, pk=pk)
        serializer = MedicineSerializer(
            medicine,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        if not has_role(request.user, ["ADMIN"]):
            return Response(
                {"error": "Only admin can delete medicines."},
                status=status.HTTP_403_FORBIDDEN
            )

        medicine = get_object_or_404(Medicine, pk=pk)
        medicine.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


class PharmacySaleViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
  
    @extend_schema(
        request=PharmacySaleSerializer,
        responses={200: PharmacySaleSerializer(many=True)},
        description="Retrieve a list of all pharmacy sales.",
        summary="List all pharmacy sales"
    )
    def list(self, request):
        sales = PharmacySale.objects.all()
        serializer = PharmacySaleSerializer(sales, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        sale = get_object_or_404(PharmacySale, pk=pk)
        serializer = PharmacySaleSerializer(sale)
        return Response(serializer.data)

    def create(self, request):
        serializer = PharmacySaleSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, pk=None):
        sale = get_object_or_404(PharmacySale, pk=pk)
        serializer = PharmacySaleSerializer(sale, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

 

    def destroy(self, request, pk=None):
        sale = get_object_or_404(PharmacySale, pk=pk)
        sale.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)