from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Appointment


@shared_task
def send_appointment_reminders(hours=1):
   

    now = timezone.now()
    time_window = now + timedelta(hours=hours)

    upcoming_appointments = Appointment.objects.filter(
        date__gte=now,
        date__lte=time_window,
        reminder_sent=False,
        status="APPROVED",
    )

    emails_sent = 0

    for appointment in upcoming_appointments:
        patient = appointment.patient

        if not patient or not patient.user.email:
            continue

        patient_email = patient.user.email

        patient_name = (
            f"{patient.user.first_name} {patient.user.last_name}".strip()
            or patient.user.username
        )

        doctor_name = (
            f"{appointment.doctor.user.first_name} {appointment.doctor.user.last_name}".strip()
            or appointment.doctor.user.username
        )

        appointment_time = timezone.localtime(
            appointment.date
        ).strftime("%d %B %Y, %I:%M %p")

        subject = "Appointment Reminder - EverCare Hospital"

        message = (
            f"Hello {patient_name},\n\n"
            f"This is a reminder that you have an appointment within the next {hours} hour(s).\n\n"
            f"Doctor: Dr. {doctor_name}\n"
            f"Date & Time: {appointment_time}\n"
            f"Reason: {appointment.problem}\n\n"
            f"Please arrive a few minutes early.\n\n"
            f"Thank you,\n"
            f"EverCare Hospital"
        )

        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[patient_email],
                fail_silently=False,
            )

            appointment.reminder_sent = True
            appointment.save(update_fields=["reminder_sent"])

            emails_sent += 1

            print(f"Reminder sent to {patient_email}")

        except Exception as e:
            print(f"Failed to send reminder to {patient_email}: {e}")

    return f"{emails_sent} reminder(s) sent."