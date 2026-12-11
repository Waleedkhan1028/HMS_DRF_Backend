from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from .models import Appointment

def send_appointment_reminders(hours=1):
   
    now = timezone.now()
    time_window = now + timedelta(hours=hours)

  
    # Include appointments from 15 mins ago up to 1 hour in the future to handle slight time drift
    upcoming_appointments = Appointment.objects.filter(
        date__gte=now - timedelta(minutes=15),
        date__lte=time_window,
        reminder_sent=False,
        status__in=['PENDING', 'APPROVED']
    )


    emails_sent_count = 0

    
    for appointment in upcoming_appointments:
        patient = appointment.patient
        patient_email = patient.user.email if (patient and patient.user) else None

      
        if not patient_email:
            continue

        patient_name = f"{patient.user.first_name} {patient.user.last_name}".strip() or patient.user.username
        doctor_name = f"{appointment.doctor.user.first_name} {appointment.doctor.user.last_name}".strip() or appointment.doctor.user.username
        appointment_time = appointment.date.strftime("%Y-%m-%d %H:%M UTC")

        subject = "Appointment Reminder - Hospital Management System"
        message = (
            f"Hello {patient_name},\n\n"
            f"This is a friendly reminder that your appointment is scheduled in 1 hour!\n\n"
            f"Doctor: Dr. {doctor_name}\n"
            f"Date & Time: {appointment_time}\n"
            f"Reason: {appointment.problem}\n\n"
            f"Please be ready on time.\n\n"
            f"Best regards,\n"
            f"Hospital Management Team"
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
            appointment.save(update_fields=['reminder_sent'])
            emails_sent_count += 1
            print(f"Sent appointment reminder email to {patient_email}")

        except Exception as e:
            print(f"Failed to send email to {patient_email}: {e}")

    return f"Sent {emails_sent_count} appointment reminder email(s)."
