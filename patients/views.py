from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.shortcuts import get_object_or_404
from .models import Patient
from .serializers import PatientSerializer


class PatientListView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PatientSerializer

    def get(self, request):
        if request.user.role == 'ADMIN':
            patients = Patient.objects.all()
        elif request.user.role == 'DOCTOR':
            patients = Patient.objects.filter(appointments__doctor__user=request.user).distinct()
        else:
            return Response(
                {"error": "You do not have permission to view this data."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = PatientSerializer(patients, many=True)
        return Response(serializer.data)


class PatientDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PatientSerializer

    def _can_view(self, user, patient):
        if user.role == 'ADMIN' or user == patient.user:
            return True
        if user.role == 'DOCTOR':
            return patient.appointments.filter(doctor__user=user).exists()
        return False

    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk)
        if not self._can_view(request.user, patient):
            return Response(
                {"error": "You do not have permission to view this patient."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = PatientSerializer(patient)
        return Response(serializer.data)

    def put(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk)
        if request.user != patient.user and request.user.role != 'ADMIN':
            return Response(
                {"error": "You cannot edit someone else's profile"},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = PatientSerializer(patient, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
