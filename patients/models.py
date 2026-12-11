from django.db import models
from accounts.models import User

class Patient(models.Model):
    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ]
    
    user = models.OneToOneField( User,on_delete=models.CASCADE,related_name='patient_profile')
    # email = models.EmailField(blank=True, default="")
    age = models.PositiveIntegerField(null=True, blank=True)
    contact = models.CharField(max_length=15, null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True, blank=True)
    birth_date = models.DateField(null=True, blank=True)
   

    def __str__(self):
        return self.user.username
