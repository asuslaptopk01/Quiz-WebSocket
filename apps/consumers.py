import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from apps.models import Score


class QuizConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'quiz_room'
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

        leaderboard = await self.get_leaderboard_data()
        await self.send(text_data=json.dumps({"type": "leaderboard_update",
                                              "data": leaderboard,}))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def question_notification(self, event):
        await self.send(text_data=json.dumps({
            "type": "question_notification",
            "question_id": event["question_id"],
            "question": event["question"],
            "category": event["category"],
            "difficulty": event["difficulty"],
            "options": event["options"],
            "time_limit": event.get("time_limit", 30),
        }))

    async def leaderboard_update(self, event):
        await self.send(text_data=json.dumps({
            "type": "leaderboard_update",
            "data": event["data"],
        }))

    @database_sync_to_async
    def get_leaderboard_data(self):
        scores = Score.objects.select_related('user').order_by('-points')
        return [
            {"player_id": s.user.id, "username": s.user.username, "points": s.points}
            for s in scores
        ]