from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from drf_spectacular.utils import extend_schema, OpenApiResponse
from django_filters.rest_framework import DjangoFilterBackend

from core.permissions import HasRole
from .models import LabTest, LabReport
from .serializers import LabTestSerializer, LabReportSerializer


class LabCatalogPermission(HasRole):
    allowed_roles = ('LAB_TECH', 'DOCTOR', 'ADMIN')


class LabReportAccessPermission(HasRole):
    allowed_roles = ('LAB_TECH', 'DOCTOR', 'PATIENT', 'ADMIN')


class LabTestViewSet(viewsets.ModelViewSet):
    queryset = LabTest.objects.all()
    serializer_class = LabTestSerializer
    permission_classes = [LabCatalogPermission]

    def perform_create(self, serializer):
        if self.request.user.role not in ["ADMIN", "LAB_TECH"]:
            raise PermissionDenied("Only lab technicians and admins can create lab tests.")
        serializer.save()

    def perform_update(self, serializer):
        if self.request.user.role not in ["ADMIN", "LAB_TECH"]:
            raise PermissionDenied("Only lab technicians and admins can update lab tests.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user.role != "ADMIN":
            raise PermissionDenied("Only admins can delete lab tests.")
        instance.delete()


@extend_schema(
    summary="Lab Report ViewSet",
    description=(
        "Doctors and admins order lab reports; lab technicians and admins enter results "
        "and upload report files; patients can view and download their own reports."
    ),
    responses={
        200: OpenApiResponse(
            response=LabReportSerializer(many=True),
            description="Lab reports retrieved successfully.",
        )
    },
)
class LabReportViewSet(viewsets.ModelViewSet):
    serializer_class = LabReportSerializer
    permission_classes = [LabReportAccessPermission]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['appointment_id']

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]

    def get_queryset(self):
        user = self.request.user
        if user.role == "PATIENT":
            qs = LabReport.objects.filter(appointment__patient__user=user)
        elif user.role == "DOCTOR":
            qs = LabReport.objects.filter(appointment__doctor__user=user)
        elif user.role in ["LAB_TECH", "ADMIN"]:
            qs = LabReport.objects.all()
        else:
            qs = LabReport.objects.none()

        appointment_id = self.request.query_params.get('appointment')
        if appointment_id:
            qs = qs.filter(appointment__id=appointment_id)

        return qs

    def perform_create(self, serializer):
        if self.request.user.role not in ["ADMIN", "DOCTOR"]:
            raise PermissionDenied("Only doctors and admins can order lab reports.")
        appointment = serializer.validated_data.get("appointment")
        if self.request.user.role == "DOCTOR" and appointment.doctor.user != self.request.user:
            raise PermissionDenied("You can only order lab tests for your own appointments.")
        serializer.save()

    def perform_update(self, serializer):
        if self.request.user.role not in ["ADMIN", "LAB_TECH"]:
            raise PermissionDenied("Only lab technicians and admins can update lab reports.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user.role != "ADMIN":
            raise PermissionDenied("Only admins can delete lab reports.")
        instance.delete()
