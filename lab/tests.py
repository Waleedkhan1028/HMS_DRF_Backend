import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_lab_tests_requires_authentication():
    client = APIClient()
    response = client.get('/api/lab/tests/')

    assert response.status_code == 401


@pytest.mark.django_db
def test_lab_tech_can_create_and_list_lab_test():
    lab_tech = User.objects.create_user(
        username='tech_lab',
        email='tech_lab@example.com',
        password='Password@123',
        role='LAB_TECH',
    )

    client = APIClient()
    client.force_authenticate(user=lab_tech)

    create_res = client.post(
        '/api/lab/tests/',
        {
            'name': 'Complete Blood Count',
            'description': 'Standard blood panel',
            'price': '500.00',
        },
    )
    assert create_res.status_code == 201
    assert create_res.data['name'] == 'Complete Blood Count'

    list_res = client.get('/api/lab/tests/')
    assert list_res.status_code == 200
    assert len(list_res.data) == 1


@pytest.mark.django_db
def test_doctor_and_patient_cannot_create_lab_test():
    doctor = User.objects.create_user(
        username='dr_lab',
        email='dr_lab@example.com',
        password='Password@123',
        role='DOCTOR',
    )
    patient = User.objects.create_user(
        username='patient_lab',
        email='patient_lab@example.com',
        password='Password@123',
        role='PATIENT',
    )

    client = APIClient()
    payload = {
        'name': 'MRI Brain',
        'description': 'Imaging scan',
        'price': '12000.00',
    }

    client.force_authenticate(user=doctor)
    assert client.post('/api/lab/tests/', payload).status_code == 403

    client.force_authenticate(user=patient)
    assert client.get('/api/lab/tests/').status_code == 403
