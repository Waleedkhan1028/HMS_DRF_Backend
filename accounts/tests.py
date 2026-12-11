from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
User = get_user_model()
import pytest



@pytest.mark.django_db
def test_login_success():
    User.objects.create_user(username='waleed', password='Khan@1028')
    
    client = APIClient()
    response = client.post('/api/accounts/login/', {'username': 'waleed', 'password': 'Khan@1028'})
    
    assert response.status_code == 200
    assert 'access' in response.data
    assert 'refresh' in response.data

@pytest.mark.django_db
def test_login_invalid_password():
    User.objects.create_user(username='waleed', password='Khan@1028')
    
    client = APIClient()
    response = client.post('/api/accounts/login/', {'username': 'waleed', 'password': 'WrongPassword123'})
    
    assert response.status_code == 401

@pytest.mark.django_db
def test_login_user_not_found():
    client = APIClient()
    response = client.post('/api/accounts/login/', {'username': 'nonexistent', 'password': 'Khan@1028'})
    
    assert response.status_code == 401