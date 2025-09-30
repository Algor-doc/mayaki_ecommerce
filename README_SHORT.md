# mayaki_ecommerce - backend

## Prérequis
- Python 3.11
- Docker (optionnel)
- .venv activé

## Installation locale (sans Docker)
1. python -m venv .venv
2. .\.venv\Scripts\Activate.ps1
3. python -m pip install -r requirements.txt
4. créer .env (DB_*, SECRET_KEY, STRIPE keys, FRONTEND_* urls)
5. python manage.py makemigrations
6. python manage.py migrate
7. python manage.py createsuperuser
8. python manage.py runserver

## Avec Docker
1. remplir .env
2. docker compose up --build -d
3. docker compose exec web python manage.py migrate
4. docker compose exec web python manage.py createsuperuser
