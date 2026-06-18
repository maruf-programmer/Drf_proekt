from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AuthApiTests(APITestCase):
    def test_user_can_register_as_client(self):
        response = self.client.post(
            '/auth/register/',
            {
                'username': 'client1',
                'email': 'client1@example.com',
                'password': 'StrongPass123!',
                'role': 'client',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='client1').exists())
        self.assertNotIn('password', response.data)

    def test_login_returns_jwt_tokens(self):
        User.objects.create_user(
            username='freelancer1',
            email='freelancer1@example.com',
            password='StrongPass123!',
            role='freelancer',
        )

        response = self.client.post(
            '/auth/login/',
            {'username': 'freelancer1', 'password': 'StrongPass123!'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

# Create your tests here.
