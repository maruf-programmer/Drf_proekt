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

## Jamoa uchun davom ettirish yo'riqnomasi

Bu loyiha 4 ta backend dasturchi orasida bo'lingan. 1-qism tayyor: `accounts` app ichida user, role, JWT va permission asoslari bor. Qolgan dasturchilar yangi app ochib, shu auth qismiga ulanib ishlashi kerak.

Har bir yangi app qo'shilganda `config/settings.py` ichidagi `INSTALLED_APPS` ro'yxatiga app nomi qo'shiladi va `config/urls.py` ichida URL ulanadi.

### 2-dasturchi: Project Management

Tavsiya qilingan branch:

```bash
git checkout main
git pull
git checkout -b feature/project-management
python manage.py startapp projects
```

`projects/models.py` ichida `Project` modeli yoziladi:

```python
from django.conf import settings
from django.db import models


class Project(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        IN_PROGRESS = 'in_progress', 'In progress'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='projects',
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    budget = models.DecimalField(max_digits=12, decimal_places=2)
    deadline = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
    )
    created_at = models.DateTimeField(auto_now_add=True)
```

Yoziladigan endpointlar:

- `POST /projects/` - faqat client project yaratadi
- `GET /projects/` - hamma open projectlarni ko'radi
- `GET /projects/{id}/` - project detail

Muhim logic:

- Project yaratishda `client=request.user` avtomatik qo'yiladi
- Yangi project statusi doim `open`
- `POST /projects/` uchun `IsClient` ishlatiladi
- Listda search `title` bo'yicha bo'ladi
- Budget filter uchun masalan `min_budget` va `max_budget` ishlatsa bo'ladi
- Pagination DRF settingsda tayyor

Permission import qilish:

```python
from accounts.permissions import IsClient
```

View ichida misol:

```python
def get_permissions(self):
    if self.action == 'create':
        return [IsClient()]
    return [permissions.AllowAny()]
```

### 3-dasturchi: Bid va Freelancer Workflow

Tavsiya qilingan branch:

```bash
git checkout main
git pull
git checkout -b feature/bid-system
python manage.py startapp bids
```

`bids/models.py` ichida `Bid` modeli yoziladi. Bunda `Project` modeli 2-dasturchi yozgan appdan import qilinadi:

```python
from django.conf import settings
from django.db import models
from projects.models import Project


class Bid(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        ACCEPTED = 'accepted', 'Accepted'
        REJECTED = 'rejected', 'Rejected'

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='bids',
    )
    freelancer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bids',
    )
    price = models.DecimalField(max_digits=12, decimal_places=2)
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['project', 'freelancer'],
                name='unique_freelancer_bid_per_project',
            )
        ]
```

Yoziladigan endpointlar:

- `POST /projects/{id}/bids/` - faqat freelancer bid yuboradi
- `GET /projects/{id}/bids/` - faqat project egasi bo'lgan client ko'radi

Muhim logic:

- `POST`da `freelancer=request.user` avtomatik qo'yiladi
- Freelancer bitta projectga faqat bitta bid yubora oladi
- Faqat statusi `open` bo'lgan projectga bid yuborish kerak
- Client faqat o'z projectiga kelgan bidlarni ko'ra oladi
- `IsFreelancer` permission bid yuborish uchun ishlatiladi

Permission import qilish:

```python
from accounts.permissions import IsFreelancer
```

Serializer validatsiyada tekshirish kerak:

```python
if Bid.objects.filter(project=project, freelancer=request.user).exists():
    raise serializers.ValidationError('You already sent a bid to this project.')
```

### 4-dasturchi: Contract, Review va Business Logic

Tavsiya qilingan branch:

```bash
git checkout main
git pull
git checkout -b feature/contract-review
python manage.py startapp contracts
```

`contracts/models.py` ichida `Contract` va `Review` modellari yoziladi:

```python
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from projects.models import Project


class Contract(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        FINISHED = 'finished', 'Finished'
        CANCELLED = 'cancelled', 'Cancelled'

    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name='contract',
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='client_contracts',
    )
    freelancer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='freelancer_contracts',
    )
    agreed_price = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)


class Review(models.Model):
    contract = models.OneToOneField(
        Contract,
        on_delete=models.CASCADE,
        related_name='review',
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
```

Yoziladigan endpointlar:

- `POST /bids/{id}/accept/` - client freelancerni tanlaydi
- `GET /contracts/{id}/` - client va freelancer contractni ko'radi
- `POST /contracts/{id}/finish/` - client contractni tugatadi
- `POST /contracts/{id}/review/` - client freelancerga review yozadi

Muhim logic:

- Faqat project egasi bo'lgan client bidni accept qila oladi
- Bid accept qilinganda tanlangan bid `accepted` bo'ladi
- Shu projectdagi qolgan bidlar `rejected` bo'ladi
- Project statusi `in_progress` bo'ladi
- Contract yaratiladi
- Contract tugatilganda contract statusi `finished` bo'ladi
- Contract tugatilganda project statusi `completed` bo'ladi
- Review faqat contract `finished` bo'lgandan keyin yoziladi
- Bitta contractga faqat bitta review yoziladi

Bu jarayonda transaction ishlatish tavsiya qilinadi:

```python
from django.db import transaction

with transaction.atomic():
    bid.status = 'accepted'
    bid.save()
    bid.project.bids.exclude(id=bid.id).update(status='rejected')
    bid.project.status = 'in_progress'
    bid.project.save()
```

### Birlashtirish tartibi

Merge tartibi shunday bo'lsa konflikt kam bo'ladi:

1. `feature/auth-user`
2. `feature/project-management`
3. `feature/bid-system`
4. `feature/contract-review`

Har bir dasturchi o'z ishidan keyin quyidagilarni tekshiradi:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py test
```

### Umumiy API qoidalari

- Auth kerak bo'lgan requestlarda header doim shunday bo'ladi:

```text
Authorization: Bearer ACCESS_TOKEN
```

- Client rolini tekshirish uchun `IsClient`
- Freelancer rolini tekshirish uchun `IsFreelancer`
- Pul fieldlari uchun `DecimalField` ishlatiladi
- Statuslar uchun `TextChoices` ishlatiladi
- Business logic serializer yoki view ichida aniq validatsiya bilan yoziladi
- Boshqa userga tegishli ma'lumotlarni ko'rsatmaslik shart
