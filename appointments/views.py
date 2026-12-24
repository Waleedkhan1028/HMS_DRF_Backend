from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from core.permissions import IsDoctorOrAdmin
from .models import Appointment
from .serializers import AppointmentSerializer
from .tasks import send_appointment_reminders


class AppointmentListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AppointmentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'date']

    @extend_schema(
        summary="List appointments",
        description=(
            "Returns all appointments visible to the authenticated user. "
            "Patients see only their own appointments, doctors see theirs, "
            "and admin/staff see all records. "
            "Supports filtering via query params: `status`, `date`, `reminder_sent`."
        ),
        responses={
            200: OpenApiResponse(
                response=AppointmentSerializer(many=True),
                description="Appointments retrieved successfully.",
                examples=[
                    OpenApiExample(
                        "Appointment list",
                        value={
                            "appointments": [
                                {
                                    "id": 1,
                                    "patient": 1,
                                    "doctor": 2,
                                    "date": "2024-06-01T10:00:00Z",
                                    "status": "PENDING",
                                }
                            ]
                        },
                        response_only=True,
                        summary="Typical list response",
                    ),
                    OpenApiExample(
                        "Empty list",
                        value=[],
                        response_only=True,
                        summary="No appointments match the filter",
                    ),
                ],
            ),
        },
    )
    def get_queryset(self):
        user = self.request.user
        if user.role == 'PATIENT':
            return Appointment.objects.filter(patient__user=user)
        if user.role == 'DOCTOR':
            return Appointment.objects.filter(doctor__user=user)
        if user.role == 'ADMIN':
            return Appointment.objects.all()
        return Appointment.objects.none()

    def list(self, request, *args, **kwargs):
        if request.user.role not in ('PATIENT', 'DOCTOR', 'ADMIN'):
            return Response(
                {"error": "You do not have permission to view appointments."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        if request.user.role not in ('PATIENT', 'ADMIN'):
            return Response(
                {"error": "Only patients and admins can book appointments."},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = request.data.copy()
        if request.user.role == 'PATIENT':
            try:
                data['patient'] = request.user.patient_profile.pk
            except AttributeError:
                return Response(
                    {"error": "You do not have a patient profile to book an appointment"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class AppointmentDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AppointmentSerializer

    def _can_access(self, user, appointment):
        if user.role == 'ADMIN':
            return True
        if user.role == 'DOCTOR':
            return appointment.doctor.user == user
        if user.role == 'PATIENT':
            return appointment.patient.user == user
        return False

    def get(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        if not self._can_access(request.user, appointment):
            return Response(
                {"error": "You do not have permission to view this appointment."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = AppointmentSerializer(appointment)
        return Response(serializer.data)

    def put(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        if request.user.role != 'ADMIN' and not (
            request.user.role == 'DOCTOR' and appointment.doctor.user == request.user
        ):
            return Response(
                {"error": "Only the assigned doctor or admin can update this appointment."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = AppointmentSerializer(appointment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        return self.put(request, pk)

    def delete(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        if request.user.role != 'ADMIN' and not (
            request.user.role == 'PATIENT' and appointment.patient.user == request.user
        ):
            return Response(
                {"error": "Only the patient or admin can remove this appointment."},
                status=status.HTTP_403_FORBIDDEN,
            )
        appointment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AppointmentReminderCheckView(APIView):
    permission_classes = [IsDoctorOrAdmin]

    def post(self, request):
        task = send_appointment_reminders.delay()
        return Response(
            {
                "message": "Reminder task triggered in the background.",
                "task_id": task.id,
            },
            status=status.HTTP_200_OK,
        )
