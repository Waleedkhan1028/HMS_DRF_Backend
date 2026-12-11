from rest_framework import serializers
from .models import LabTest, LabReport
from appointments.serializers import AppointmentSerializer
from drf_spectacular.utils import extend_schema_field, OpenApiTypes

class LabTestSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabTest
        fields = '__all__'


class LabReportSerializer(serializers.ModelSerializer):
    test_info = LabTestSerializer(source='test', read_only=True)
    appointment_info = AppointmentSerializer(source='appointment', read_only=True)

    report_file_url = serializers.SerializerMethodField()

    class Meta:
        model = LabReport
        fields = [
            'id', 'appointment', 'test', 'result',
            'report_file', 'report_file_url',
            'status', 'report_date',
            'test_info', 'appointment_info',
        ]

    
    def get_report_file_url(self, obj):
        if not obj.report_file:
            return None
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.report_file.url)
        return obj.report_file.url
