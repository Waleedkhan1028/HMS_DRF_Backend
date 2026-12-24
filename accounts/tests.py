import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_register_user():
    client = APIClient()
    response = client.post(
        '/api/accounts/users/register/',
        {
            'username': 'newpatient',
            'email': 'newpatient@example.com',
            'password': 'Password@123',
            'role': 'PATIENT',
        },
    )

    assert response.status_code == 201
    assert response.data['username'] == 'newpatient'
    assert response.data['role'] == 'PATIENT'


@pytest.mark.django_db
def test_register_staff_role_rejected():
    client = APIClient()
    response = client.post(
        '/api/accounts/users/register/',
        {
            'username': 'fakeadmin',
            'email': 'fakeadmin@example.com',
            'password': 'Password@123',
            'role': 'ADMIN',
        },
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_admin_can_create_staff_user():
    admin = User.objects.create_user(
        username='admin1',
        email='admin1@example.com',
        password='Password@123',
        role='ADMIN',
    )
    client = APIClient()
    client.force_authenticate(user=admin)

    response = client.post(
        '/api/accounts/users/staff/',
        {
            'username': 'pharm1',
            'email': 'pharm1@example.com',
            'password': 'Password@123',
            'role': 'PHARMACIST',
        },
    )

    assert response.status_code == 201
    assert response.data['role'] == 'PHARMACIST'


@pytest.mark.django_db
def test_login_success():
    User.objects.create_user(
        username='waleed',
        email='waleed@example.com',
        password='Khan@1028',
        role='PATIENT',
    )

    client = APIClient()
    response = client.post(
        '/api/accounts/login/',
        {'username': 'waleed', 'password': 'Khan@1028'},
    )

    assert response.status_code == 200
    assert 'access' in response.data
    assert 'refresh' in response.data


@pytest.mark.django_db
def test_login_invalid_password():
    User.objects.create_user(
        username='waleed',
        email='waleed@example.com',
        password='Khan@1028',
        role='PATIENT',
    )

    client = APIClient()
    response = client.post(
        '/api/accounts/login/',
        {'username': 'waleed', 'password': 'WrongPassword123'},
    )

    assert response.status_code == 401


@pytest.mark.django_db
def test_login_user_not_found():
    client = APIClient()
    response = client.post(
        '/api/accounts/login/',
        {'username': 'nonexistent', 'password': 'Khan@1028'},
    )

    assert response.status_code == 401


@pytest.mark.django_db
def test_me_requires_authentication():
    client = APIClient()
    response = client.get('/api/accounts/users/me/')

    assert response.status_code == 401


@pytest.mark.django_db
def test_me_authenticated():
    user = User.objects.create_user(
        username='dr_ahmed',
        email='dr_ahmed@example.com',
        password='Password@123',
        role='DOCTOR',
    )

    client = APIClient()
    client.force_authenticate(user=user)
    response = client.get('/api/accounts/users/me/')

    assert response.status_code == 200
    assert response.data['username'] == 'dr_ahmed'
    assert response.data['role'] == 'DOCTOR'
