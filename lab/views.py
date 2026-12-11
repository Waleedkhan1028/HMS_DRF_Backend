from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import LabTest, LabReport
from .serializers import LabTestSerializer, LabReportSerializer
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from django_filters.rest_framework import DjangoFilterBackend

class LabTestViewSet(viewsets.ModelViewSet):
    queryset = LabTest.objects.all()
    serializer_class = LabTestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        if self.request.user.role not in ["ADMIN", "DOCTOR"]:
            raise PermissionDenied("Only doctors and admins can create lab tests.")
        serializer.save()

    def perform_update(self, serializer):
        if self.request.user.role not in ["ADMIN", "DOCTOR"]:
            raise PermissionDenied("Only doctors and admins can update lab tests.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user.role != "ADMIN":
            raise PermissionDenied("Only admins can delete lab tests.")
        instance.delete()

@extend_schema(
    summary="Lab Report ViewSet",
    description="ViewSet for managing lab reports. Only doctors and admins can create, update, or delete lab reports. Patients can view their own lab reports.",
    # parameters=[
    #     OpenApiParameter(
    #         name="appointment",
    #         type=str,
    #         location=OpenApiParameter.QUERY,
    #         description="Filter lab reports by appointment ID.",
    #     )
    # ],
    responses={
        200: OpenApiResponse(
            response=LabReportSerializer(many=True),
            description="Lab reports retrieved successfully.",
        )
            }
)      
class LabReportViewSet(viewsets.ModelViewSet):
    serializer_class = LabReportSerializer
    permission_classes = [permissions.IsAuthenticated]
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
        else:
            qs = LabReport.objects.all()

       
        appointment_id = self.request.query_params.get('appointment')
        if appointment_id:
            qs = qs.filter(appointment__id=appointment_id)

        return qs

    def perform_create(self, serializer):
        if self.request.user.role not in ["ADMIN", "DOCTOR"]:
            raise PermissionDenied("Only doctors and admins can create lab reports.")
        serializer.save()

    def perform_update(self, serializer):
        if self.request.user.role not in ["ADMIN", "DOCTOR"]:
            raise PermissionDenied("Only doctors and admins can update lab reports.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user.role not in ["ADMIN", "DOCTOR"]:
            raise PermissionDenied("Only doctors and admins can delete lab reports.")
        instance.delete()