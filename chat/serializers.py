
from rest_framework import serializers
from .models import ChatRoom, Message



class ChatRoomSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="doctor.username", read_only=True)
    patient_name = serializers.CharField(source="patient.username", read_only=True)
    class Meta:
        model = ChatRoom
        fields = ['id', 'created_at', 'doctor', 'patient', 'patient_name','doctor_name']


class MessageSerializer(serializers.ModelSerializer):

    sender = serializers.CharField(source="sender.username", read_only=True)

    class Meta:
        model = Message
        fields = ["id","room","sender","text","created_at",]
        read_only_fields = ["sender","created_at",]