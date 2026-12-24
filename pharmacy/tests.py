import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.mark.django_db
def test_pharmacist_can_manage_medicines():
    pharmacist = User.objects.create_user(
        username='pharm_user',
        email='pharm_user@example.com',
        password='Password@123',
        role='PHARMACIST',
    )

    client = APIClient()
    client.force_authenticate(user=pharmacist)

    create_res = client.post(
        '/api/pharmacy/medicines/',
        {
            'name': 'Paracetamol 500mg',
            'manufacturer': 'GSK',
            'price': '50.00',
            'stock': 100,
            'expiry_date': '2028-12-31',
        },
    )
    assert create_res.status_code == 201
    assert len(client.get('/api/pharmacy/medicines/').data) == 1


@pytest.mark.django_db
def test_doctor_and_patient_cannot_access_pharmacy_medicines():
    doctor = User.objects.create_user(
        username='dr_pharm',
        email='dr_pharm@example.com',
        password='Password@123',
        role='DOCTOR',
    )
    patient = User.objects.create_user(
        username='patient_pharm',
        email='patient_pharm@example.com',
        password='Password@123',
        role='PATIENT',
    )

    client = APIClient()
    client.force_authenticate(user=doctor)
    assert client.get('/api/pharmacy/medicines/').status_code == 403

    client.force_authenticate(user=patient)
    assert client.get('/api/pharmacy/medicines/').status_code == 403
