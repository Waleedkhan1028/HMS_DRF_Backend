from rest_framework import serializers
from .models import Appointment
from patients.serializers import PatientSerializer
from doctors.serializers import DoctorSerializer
from django.utils import timezone
# from patients.models import Patient
from django_filters import rest_framework as django_filters


class AppointmentSerializer(serializers.ModelSerializer):
    patient_info = PatientSerializer(source='patient', read_only=True)
    doctor_info = DoctorSerializer(source='doctor', read_only=True)
  
    
    def validate_date(self, value):
       
        if value < timezone.now():
            raise serializers.ValidationError("You cannot book an appointment in the past!")
        return value

    class Meta:
        model = Appointment
        fields = ['id', 'patient', 'doctor', 'patient_info', 'doctor_info', 'date', 'problem', 'status','reminder_sent']

