from django.urls import path

from apps.views import quiz_view, login_view, register_view, answers_leaderboard_view

urlpatterns = [
    path('', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('quiz/', quiz_view, name='quiz'),
    path('quiz/leaderboard/', answers_leaderboard_view, name='leaderboard'),
]
