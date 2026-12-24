from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from appointments.models import Appointment
from doctors.models import Doctor
from patients.models import Patient

User = get_user_model()


@pytest.mark.django_db
def test_appointments_requires_authentication():
    client = APIClient()
    response = client.get('/api/appointments/')

    assert response.status_code == 401


@pytest.mark.django_db
def test_create_and_list_appointment():
    doctor_user = User.objects.create_user(
        username='dr_abbasi',
        email='dr_abbasi@example.com',
        password='Password@123',
        role='DOCTOR',
    )
    patient_user = User.objects.create_user(
        username='patient_ali',
        email='patient_ali@example.com',
        password='Password@123',
        role='PATIENT',
    )
    doctor = Doctor.objects.get(user=doctor_user)
    patient = Patient.objects.get(user=patient_user)

    client = APIClient()
    client.force_authenticate(user=patient_user)

    future_date = (timezone.now() + timedelta(days=3)).isoformat()
    create_res = client.post(
        '/api/appointments/',
        {
            'doctor': doctor.id,
            'date': future_date,
            'problem': 'Routine checkup',
        },
    )

    assert create_res.status_code == 201
    assert create_res.data['doctor'] == doctor.id
    assert create_res.data['patient'] == patient.id
    assert create_res.data['problem'] == 'Routine checkup'

    list_res = client.get('/api/appointments/')
    assert list_res.status_code == 200
    assert len(list_res.data) == 1


@pytest.mark.django_db
def test_create_appointment_past_date_rejected():
    doctor_user = User.objects.create_user(
        username='dr_sara',
        email='dr_sara@example.com',
        password='Password@123',
        role='DOCTOR',
    )
    patient_user = User.objects.create_user(
        username='patient_zain',
        email='patient_zain@example.com',
        password='Password@123',
        role='PATIENT',
    )
    doctor = Doctor.objects.get(user=doctor_user)

    client = APIClient()
    client.force_authenticate(user=patient_user)

    past_date = (timezone.now() - timedelta(days=1)).isoformat()
    response = client.post(
        '/api/appointments/',
        {
            'doctor': doctor.id,
            'date': past_date,
            'problem': 'Headache',
        },
    )

    assert response.status_code == 400
    assert 'date' in response.data


@pytest.mark.django_db
def test_update_and_delete_appointment():
    doctor_user = User.objects.create_user(
        username='dr_khan',
        email='dr_khan@example.com',
        password='Password@123',
        role='DOCTOR',
    )
    patient_user = User.objects.create_user(
        username='patient_omar',
        email='patient_omar@example.com',
        password='Password@123',
        role='PATIENT',
    )
    other_patient = User.objects.create_user(
        username='patient_other',
        email='patient_other@example.com',
        password='Password@123',
        role='PATIENT',
    )
    appointment = Appointment.objects.create(
        patient=Patient.objects.get(user=patient_user),
        doctor=Doctor.objects.get(user=doctor_user),
        date=timezone.now() + timedelta(days=2),
        problem='Fever',
        status='PENDING',
    )

    client = APIClient()
    client.force_authenticate(user=other_patient)
    assert client.get(f'/api/appointments/{appointment.id}/').status_code == 403

    client.force_authenticate(user=doctor_user)
    patch_res = client.patch(
        f'/api/appointments/{appointment.id}/',
        {'status': 'APPROVED'},
    )
    assert patch_res.status_code == 200
    assert patch_res.data['status'] == 'APPROVED'

    client.force_authenticate(user=patient_user)
    delete_res = client.delete(f'/api/appointments/{appointment.id}/')
    assert delete_res.status_code == 204
    assert not Appointment.objects.filter(id=appointment.id).exists()
