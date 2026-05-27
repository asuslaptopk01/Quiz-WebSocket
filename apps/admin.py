from django.contrib import admin
from django.contrib.admin import ModelAdmin, StackedInline

from apps.models import User, Answer, Question, Choice


# Register your models here.

@admin.register(User)
class CategoryAdmin(ModelAdmin):
    pass


class ChoiceInline(StackedInline):
    model = Choice
    extra = 4

@admin.register(Question)
class QuestionAdmin(ModelAdmin):
    inlines = [ChoiceInline]

@admin.register(Answer)
class AnswerAdmin(ModelAdmin):
    pass

@admin.register(Choice)
class ChoiceAdmin(ModelAdmin):
    pass