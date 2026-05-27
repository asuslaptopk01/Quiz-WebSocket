import json

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.http import JsonResponse
from django.shortcuts import render, redirect

from apps.models import User, Question, Answer, Score, Choice


def register_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if len(password) < 6:
            error = 'Password is too short'
            return render(request, 'auth/register.html', {'error': error})

        if User.objects.filter(username=username).exists():
            error = 'User with this username already exists'
            return render(request, 'auth/register.html', {'error': error})

        User.objects.create_user(username=username, password=password)
        return redirect('quiz')

    return render(request, 'auth/register.html', {'error': error})


def login_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = User.objects.filter(username=username).first()
        if user and check_password(password, user.password):
            login(request, user)
            return redirect('quiz')
        else:
            error = 'Incorrect username or password'
            return render(request, 'auth/login.html', {'error': error})

    return render(request, 'auth/login.html', {'error': error})


@login_required(login_url='/login/')
def quiz_view(request):
    if request.method == 'GET':
        scores = Score.objects.select_related('user').order_by('-points')
        leaderboard = [
            {
                'user': s.user,
                'score': s.points,
                'correct': Answer.objects.filter(user=s.user, is_correct=True).count(),
            }
            for s in scores
        ]
        return render(request, 'quiz.html', {'leaderboard': leaderboard})

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)

        question_id = data.get("question_id")
        option_id = str(data.get("option_id", ""))
        user = request.user

        if not question_id or not option_id:
            return JsonResponse({"error": "question_id and option_id are required"}, status=400)

        try:
            question = Question.objects.get(id=question_id)
        except Question.DoesNotExist:
            return JsonResponse({"error": "Question not found"}, status=404)

        if Answer.objects.filter(user=user, question=question).exists():
            return JsonResponse({"error": "Already answered"}, status=400)

        try:
            choice = Choice.objects.get(id=option_id)
        except Choice.DoesNotExist:
            return JsonResponse({"error": "Choice not found"}, status=404)

        is_correct = choice.is_correct

        Answer.objects.create(user=user, question=question, choice=choice, is_correct=is_correct)
        score_obj, _ = Score.objects.get_or_create(user=user)
        if is_correct:
            score_obj.points += 10
            score_obj.save()
        else:
            score_obj.save()

        return JsonResponse({"status": "success", "is_correct": is_correct, "new_points": score_obj.points, })


def answers_leaderboard_view(request):
    scores = Score.objects.select_related('user').order_by('-points')
    leaderboard = [{
        'username': s.user.username,
        'player_id': s.user.id,
        'points': s.points,
        'correct': Answer.objects.filter(user=s.user, is_correct=True).count(),
    } for s in scores]

    return JsonResponse({'leaderboard': leaderboard})
