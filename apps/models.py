from django.contrib.auth.models import AbstractUser
from django.db.models import Model, CharField, IntegerField, TextChoices, ForeignKey, CASCADE, BooleanField, \
    DateTimeField


# Create your models here.

class User(AbstractUser):
    username = CharField(max_length=70, unique=True)
    score = IntegerField(default=0)

    def __str__(self):
        return self.username


class Question(Model):
    class QuestionDifficultyType(TextChoices):
        EASY = 'easy', 'Easy'
        MEDIUM = 'medium', 'Medium'
        HARD = 'hard', 'Hard'

    class QuestionCategoryType(TextChoices):
        GEOGRAPHY = 'geography', 'Geography'
        BIOLOGY = 'biology', 'Biology'
        MATHS = 'maths', 'Maths'
        PROGRAMMING = 'programming', 'Programming'
        ZOOLOGY = 'zoology', 'Zoology'
        OTHER = 'other', 'Other'

    name = CharField(max_length=111)
    difficulty = CharField(max_length=7, choices=QuestionDifficultyType)
    category = CharField(max_length=20, choices=QuestionCategoryType, default=QuestionCategoryType.OTHER)
    correct_answer = CharField(max_length=255)
    created_at = DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Choice(Model):
    question = ForeignKey(Question, on_delete=CASCADE, related_name='choices')
    text = CharField(max_length=255)
    is_correct = BooleanField(default=False)

    def __str__(self):
        return self.text


class Answer(Model):
    user = ForeignKey(User, on_delete=CASCADE, related_name='answers')
    question = ForeignKey(Question, on_delete=CASCADE, related_name='answers')
    choice = ForeignKey(Choice, on_delete=CASCADE)
    is_correct = BooleanField(default=False)

    def __str__(self):
        return self.choice


class Score(Model):
    user = ForeignKey(User, on_delete=CASCADE, related_name='scores')
    points = IntegerField(default=0)

    def __str__(self):
        return self.user.username