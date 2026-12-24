from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from .models import DoctorNote, Prescription
from .serializers import DoctorNoteSerializer, PrescriptionSerializer
from appointments.models import Appointment

class DoctorNoteDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = DoctorNoteSerializer

    def get(self, request, appointment_id):
       
        appointment = get_object_or_404(Appointment, pk=appointment_id)
        
       
        try:
            is_doctor = (request.user.role == 'DOCTOR' and request.user.doctor_profile == appointment.doctor)
        except AttributeError:
            is_doctor = False
            
        try:
            is_patient = (request.user.role == 'PATIENT' and request.user.patient_profile == appointment.patient)
        except AttributeError:
            is_patient = False
            
        if request.user.role != 'ADMIN' and not is_doctor and not is_patient:
            return Response({"error": "You are not authorized to view this note"}, status=status.HTTP_403_FORBIDDEN)
            
        note = get_object_or_404(DoctorNote, appointment_id=appointment_id)
        serializer = DoctorNoteSerializer(note)
        return Response(serializer.data)

    def post(self, request, appointment_id):
        if DoctorNote.objects.filter(appointment_id=appointment_id).exists():
            return Response({"error": "Note already exists for this appointment"}, status=status.HTTP_400_BAD_REQUEST)
        
        
        appointment = get_object_or_404(Appointment, pk=appointment_id)
        
      
        try:
            if request.user.role != 'ADMIN' and request.user.doctor_profile != appointment.doctor:
                return Response({"error": "You are not the doctor assigned to this appointment"}, status=status.HTTP_403_FORBIDDEN)
        except AttributeError:
            return Response({"error": "You do not have a doctor profile to perform this action"}, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data.copy() if hasattr(request.data, 'copy') else request.data
        data['appointment'] = appointment_id
        serializer = DoctorNoteSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, appointment_id):
        note = get_object_or_404(DoctorNote, appointment_id=appointment_id)
        
        try:
            if request.user.role != 'ADMIN' and request.user.doctor_profile != note.appointment.doctor:
                return Response({"error": "You are not the doctor assigned to this appointment"}, status=status.HTTP_403_FORBIDDEN)
        except AttributeError:
            return Response({"error": "You do not have a doctor profile to perform this action"}, status=status.HTTP_403_FORBIDDEN)

        serializer = DoctorNoteSerializer(note, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PrescriptionDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PrescriptionSerializer

    def get(self, request, appointment_id):
        from appointments.models import Appointment
        appointment = get_object_or_404(Appointment, pk=appointment_id)
        
       
        try:
            is_doctor = (request.user.role == 'DOCTOR' and request.user.doctor_profile == appointment.doctor)
        except AttributeError:
            is_doctor = False
            
        try:
            is_patient = (request.user.role == 'PATIENT' and request.user.patient_profile == appointment.patient)
        except AttributeError:
            is_patient = False
            
        if request.user.role != 'ADMIN' and not is_doctor and not is_patient:
            return Response({"error": "You are not authorized to view this prescription"}, status=status.HTTP_403_FORBIDDEN)

        prescription = get_object_or_404(Prescription, appointment_id=appointment_id)
        serializer = PrescriptionSerializer(prescription)
        return Response(serializer.data)

    def post(self, request, appointment_id):
        if Prescription.objects.filter(appointment_id=appointment_id).exists():
            return Response({"error": "Prescription already exists for this appointment"}, status=status.HTTP_400_BAD_REQUEST)

        from appointments.models import Appointment
        appointment = get_object_or_404(Appointment, pk=appointment_id)
        
      
        try:
            if request.user.role != 'ADMIN' and request.user.doctor_profile != appointment.doctor:
                return Response({"error": "You are not the doctor assigned to this appointment"}, status=status.HTTP_403_FORBIDDEN)
        except AttributeError:
            return Response({"error": "You do not have a doctor profile to perform this action"}, status=status.HTTP_403_FORBIDDEN)

        data = request.data.copy() if hasattr(request.data, 'copy') else request.data
        data['appointment'] = appointment_id
        serializer = PrescriptionSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, appointment_id):
        prescription = get_object_or_404(Prescription, appointment_id=appointment_id)
        
        try:
            if request.user.role != 'ADMIN' and request.user.doctor_profile != prescription.appointment.doctor:
                return Response({"error": "You are not the doctor assigned to this appointment"}, status=status.HTTP_403_FORBIDDEN)
        except AttributeError:
            return Response({"error": "You do not have a doctor profile to perform this action"}, status=status.HTTP_403_FORBIDDEN)

        serializer = PrescriptionSerializer(prescription, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PrescriptionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PrescriptionSerializer

    def get(self, request):
        user = request.user
        if user.role == 'PATIENT':
            prescriptions = Prescription.objects.filter(appointment__patient__user=user)
        elif user.role == 'DOCTOR':
            prescriptions = Prescription.objects.filter(appointment__doctor__user=user)
        elif user.role in ('PHARMACIST', 'ADMIN'):
            prescriptions = Prescription.objects.all()
        else:
            return Response(
                {"error": "You do not have permission to view prescriptions."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = PrescriptionSerializer(prescriptions, many=True)
        return Response(serializer.data)
