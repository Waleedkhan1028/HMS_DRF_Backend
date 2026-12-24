from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from core.permissions import HasRole
from .models import ChatRoom, Message
from .serializers import ChatRoomSerializer, MessageSerializer


class ChatParticipantPermission(HasRole):
    allowed_roles = ('DOCTOR', 'PATIENT')


class ChatRoomViewSet(viewsets.ModelViewSet):
    serializer_class = ChatRoomSerializer
    permission_classes = [ChatParticipantPermission]

    def get_queryset(self):
        user = self.request.user
        return (
            ChatRoom.objects.filter(doctor=user) |
            ChatRoom.objects.filter(patient=user)
        ).order_by("-created_at")

    def perform_create(self, serializer):
        if self.request.user.role != 'DOCTOR':
            raise PermissionDenied("Only doctors can start chat rooms.")
        serializer.save(doctor=self.request.user)


class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [ChatParticipantPermission]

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
        room = serializer.validated_data.get("room")
        if self.request.user not in (room.doctor, room.patient):
            raise PermissionDenied("You are not a participant in this chat room.")
        serializer.save(sender=self.request.user)
