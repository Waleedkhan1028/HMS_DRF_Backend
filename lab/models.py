from django.db import models
from appointments.models import Appointment


class LabTest(models.Model):
    name        = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price       = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name


class LabReport(models.Model):
    STATUS_CHOICES = [
        ('PENDING',   'Pending'),
        ('COMPLETED', 'Completed'),
    ]

    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='lab_reports')
    test = models.ForeignKey(LabTest, on_delete=models.CASCADE, related_name='reports')
    result = models.TextField(blank=True)
    report_file = models.FileField(upload_to='lab_reports/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    report_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.test.name} — {self.appointment} ({self.get_status_display()})"
