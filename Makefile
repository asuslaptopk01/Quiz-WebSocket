run:
	#python3 manage.py runserver 0.0.0.0:8002
	.venv/bin/daphne -b 0.0.0.0 -p 8002 QuizWS.asgi:application

mig:
	python3 manage.py makemigrations
	python3 manage.py migrate
