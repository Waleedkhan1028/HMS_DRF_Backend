from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User
from patients.models import Patient
from doctors.models import Doctor

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.role == 'PATIENT':
            Patient.objects.create(user=instance)
        elif instance.role == 'DOCTOR':
            Doctor.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if instance.role == 'PATIENT':
        try:
            instance.patient_profile.save()

        except Patient.DoesNotExist:
            pass
    elif instance.role == 'DOCTOR':
        try:
            instance.doctor_profile.save()

        except Doctor.DoesNotExist:
            pass
