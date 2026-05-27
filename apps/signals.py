from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.models import Choice, Score, Answer


@receiver(post_save, sender=Choice)
def send_question_when_choices_ready(sender, instance, created, **kwargs):
    if not created:
        return
    question = instance.question
    choices = question.choices.all()
    if choices.count() >= 4:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "quiz_room",
            {
                "type": "question_notification",
                "question_id": question.id,
                "question": question.name,
                "category": question.category,
                "difficulty": question.difficulty,
                "options": [{"id": o.id, "text": o.text} for o in choices],
                "time_limit": 30,
            }
        )


@receiver(post_save, sender=Score)
def send_leaderboard_on_score_update(sender, instance, **kwargs):
    channel_layer = get_channel_layer()
    scores = Score.objects.select_related("user").order_by("-points")
    data = [
        {
            "player_id": s.user.id,
            "username": s.user.username,
            "points": s.points,
            "correct": Answer.objects.filter(user=s.user, is_correct=True).count(),
        }
        for s in scores
    ]
    async_to_sync(channel_layer.group_send)(
        "quiz_room",
        {
            "type": "leaderboard_update",
            "data": data,
        }
    )
