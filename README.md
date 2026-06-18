# Freelance Marketplace API - Auth/User qismi

Bu branch 1-dasturchi vazifasi uchun tayyorlangan: custom user, rollar, JWT authentication, register/login/logout endpointlari va permission asoslari.

## Texnologiyalar

- Python
- Django
- Django Rest Framework
- PostgreSQL
- JWT Authentication

## O'rnatish

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

`.env` ichida PostgreSQL ma'lumotlarini o'zingizdagi databasega moslang.

## Endpointlar

### Register

`POST /auth/register/`

```json
{
  "username": "client1",
  "email": "client1@example.com",
  "password": "StrongPass123!",
  "role": "client",
  "bio": "Project owner"
}
```

`role` qiymati faqat `client` yoki `freelancer` bo'lishi mumkin.

### Login

`POST /auth/login/`

```json
{
  "username": "client1",
  "password": "StrongPass123!"
}
```

Javob:

```json
{
  "refresh": "...",
  "access": "..."
}
```

Keyingi requestlarda header:

```text
Authorization: Bearer ACCESS_TOKEN
```

### Refresh token

`POST /auth/refresh/`

```json
{
  "refresh": "REFRESH_TOKEN"
}
```

### Logout

`POST /auth/logout/`

```json
{
  "refresh": "REFRESH_TOKEN"
}
```

### Current user

`GET /auth/me/`

Login bo'lgan user ma'lumotlarini qaytaradi.

## Permission asoslari

`accounts/permissions.py` ichida keyingi qismlar uchun tayyor permissionlar bor:

- `IsClient`
- `IsFreelancer`

Masalan project yaratishda:

```python
permission_classes = [IsClient]
```

Bid yuborishda:

```python
permission_classes = [IsFreelancer]
```
