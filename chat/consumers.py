import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone

from accounts.models import CustomUser

from .models import Message


class ChatConsumer(AsyncWebsocketConsumer):
    active_rooms = {}

    async def connect(self):
        self.user = self.scope["user"]
        if not self.user or isinstance(self.user, AnonymousUser) or not self.user.is_authenticated:
            await self.close(code=4401)
            return

        self.other_user_id = int(self.scope["url_route"]["kwargs"]["user_id"])
        participants = sorted([self.user.id, self.other_user_id])
        self.room_group_name = f"chat_{participants[0]}_{participants[1]}"

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        self._track_room_join()
        await self._set_presence(True)
        await self._mark_messages_as_read()
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "messages_read",
                "reader_id": self.user.id,
            },
        )

    async def disconnect(self, close_code):
        if getattr(self, "user", None) and self.user.is_authenticated:
            self._track_room_leave()
            await self._refresh_presence()
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data.get("message", "").strip()
        if not message:
            await self.send(
                text_data=json.dumps(
                    {
                        "type": "error",
                        "error": "Empty messages are not allowed.",
                    }
                )
            )
            return

        receiver = await self._get_other_user()
        saved_message = await self._save_message(receiver, message, self._is_user_active_in_room(receiver.id))
        payload = {
            "type": "chat_message",
            "message_id": saved_message.id,
            "message": saved_message.content,
            "sender_id": self.user.id,
            "receiver_id": receiver.id,
            "timestamp": saved_message.timestamp.strftime("%b %d, %Y %I:%M %p"),
            "is_read": saved_message.is_read,
        }
        await self.channel_layer.group_send(self.room_group_name, payload)

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    async def messages_read(self, event):
        await self.send(text_data=json.dumps({"type": "messages_read", **event}))

    @database_sync_to_async
    def _get_other_user(self):
        return CustomUser.objects.get(pk=self.other_user_id)

    @database_sync_to_async
    def _save_message(self, receiver, content, is_read):
        message = Message.objects.create(
            sender=self.user,
            receiver=receiver,
            content=content,
            is_read=is_read,
            read_at=timezone.now() if is_read else None,
        )
        return message

    @database_sync_to_async
    def _mark_messages_as_read(self):
        Message.objects.filter(
            sender_id=self.other_user_id,
            receiver=self.user,
            is_read=False,
        ).update(is_read=True, read_at=timezone.now())

    @database_sync_to_async
    def _set_presence(self, is_online):
        CustomUser.objects.filter(pk=self.user.pk).update(
            is_online=is_online,
            last_seen=timezone.now(),
        )

    @database_sync_to_async
    def _refresh_presence(self):
        is_online = any(self.user.id in room_users for room_users in self.active_rooms.values())
        CustomUser.objects.filter(pk=self.user.pk).update(
            is_online=is_online,
            last_seen=timezone.now(),
        )

    def _track_room_join(self):
        room_users = self.active_rooms.setdefault(self.room_group_name, set())
        room_users.add(self.user.id)

    def _track_room_leave(self):
        room_users = self.active_rooms.get(self.room_group_name, set())
        room_users.discard(self.user.id)
        if not room_users:
            self.active_rooms.pop(self.room_group_name, None)

    def _is_user_active_in_room(self, user_id):
        room_users = self.active_rooms.get(self.room_group_name, set())
        return user_id in room_users
