from rest_framework import serializers
from .models import DoctorNote, Prescription

class DoctorNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = DoctorNote
        fields = '__all__'

class PrescriptionSerializer(serializers.ModelSerializer):
    appointment_info = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Prescription
        fields = ['id', 'appointment', 'medications', 'instructions', 'created_at', 'appointment_info']

    def get_appointment_info(self, obj):
        from appointments.serializers import AppointmentSerializer
        return AppointmentSerializer(obj.appointment).data
