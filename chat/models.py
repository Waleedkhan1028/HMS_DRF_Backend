from django.db import models
from accounts.models import User


class ChatRoom(models.Model):
    patient = models.ForeignKey(User,on_delete=models.CASCADE,related_name="patient_rooms")

    doctor = models.ForeignKey(User,on_delete=models.CASCADE,related_name="doctor_rooms")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.username} - {self.doctor.username}"


class Message(models.Model):

    room = models.ForeignKey(ChatRoom,on_delete=models.CASCADE, related_name="messages")

    sender = models.ForeignKey(User,on_delete=models.CASCADE)

    text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text