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
        patients = Patient.objects.all()
        serializer = PatientSerializer(patients, many=True)
        if request.user.role == 'DOCTOR' or request.user.role == 'ADMIN':
            return Response(serializer.data)
        else:
            return Response({"error": "You do not have permission to view this data."}, status=status.HTTP_403_FORBIDDEN)

class PatientDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PatientSerializer

   
    def get(self, request, pk):

        patient = get_object_or_404(Patient, pk=pk)
        serializer = PatientSerializer(patient)
        return Response(serializer.data)


    def put(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk)
        
       
        if request.user != patient.user and request.user.role != 'ADMIN':
            return Response({"error": "You cannot edit someone else's profile"}, status=status.HTTP_403_FORBIDDEN)
            
        serializer = PatientSerializer(patient, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
