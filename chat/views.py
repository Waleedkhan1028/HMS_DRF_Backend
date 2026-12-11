from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import ChatRoom, Message
from .serializers import ChatRoomSerializer, MessageSerializer


class ChatRoomViewSet(viewsets.ModelViewSet):
    serializer_class = ChatRoomSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return (
            ChatRoom.objects.filter(doctor=user) |
            ChatRoom.objects.filter(patient=user)
        ).order_by("-created_at")


class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = (
            Message.objects.filter(room__doctor=user) |
            Message.objects.filter(room__patient=user)
        )

        room_id = self.request.query_params.get("room")
        if room_id:
            queryset = queryset.filter(room_id=room_id)

        return queryset.order_by("created_at")

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)