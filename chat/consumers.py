import json
from urllib.parse import parse_qs

from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

from rest_framework_simplejwt.tokens import AccessToken

from accounts.models import User
from .models import ChatRoom, Message


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):

        
        self.room_id = self.scope["url_route"]["kwargs"]["room_id"]

        
        self.group_name = f"chat_{self.room_id}"

        
        query_params = parse_qs(self.scope["query_string"].decode())
        token = query_params.get("token")

        
        if not token:
            await self.close()
            return

        try:
            
            access_token = AccessToken(token[0])

        
            user_id = access_token["user_id"]

            
            self.user = await self.get_user(user_id)

        except Exception:
            await self.close()
            return

    
        if not await self.user_in_room():
            await self.close()
            return


        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        
        await self.accept()

    async def disconnect(self, close_code):

        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get("message")
        if not message:
            return

        msg = await self.save_message(message)

        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat_message",
                "id": msg.id,
                "room": msg.room_id,
                "sender": self.user.username,
                "text": message,
                "created_at": msg.created_at.isoformat(),
            }
        )

    async def chat_message(self, event):
        await self.send(
            text_data=json.dumps({
                "id": event["id"],
                "room": event["room"],
                "sender": event["sender"],
                "text": event["text"],
                "created_at": event["created_at"],
            })
        )

    @database_sync_to_async
    def get_user(self, user_id):
        return User.objects.get(id=user_id)

    @database_sync_to_async
    def user_in_room(self):
        return ChatRoom.objects.filter(
            id=self.room_id,
            doctor=self.user
        ).exists() or ChatRoom.objects.filter(
            id=self.room_id,
            patient=self.user
        ).exists()

    @database_sync_to_async
    def save_message(self, message):
        room = ChatRoom.objects.get(id=self.room_id)
        return Message.objects.create(
            room=room,
            sender=self.user,
            text=message
        )