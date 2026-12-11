# from datetime import timedelta
# import pytest
# from django.contrib.auth import get_user_model
# from django.utils import timezone
# from rest_framework.test import APIClient

# from appointments.models import Appointment
# from doctors.models import Doctor
# from patients.models import Patient

# User = get_user_model()


# @pytest.mark.django_db
# def test_appointment_creation_success():
#     doctor_user = User.objects.create_user(
#         username='abbasi', email='abbasi@example.com', password='Password@123', role='DOCTOR'
#     )
#     patient_user = User.objects.create_user(
#         username='arbazi', email='arbazi@example.com', password='Khan@1028', role='PATIENT'
#     )

#     doctor_profile = Doctor.objects.get(user=doctor_user)
#     patient_profile = Patient.objects.get(user=patient_user)

#     client = APIClient()
#     client.force_authenticate(user=patient_user)

#     future_date = (timezone.now() + timedelta(days=5)).isoformat()

#     response = client.post(
#         '/api/appointments/',
#         {
#             'doctor': doctor_profile.id,
#             'date': future_date,
#             'problem': 'Test problem',
#             'status': 'PENDING',
#         },
#     )

#     assert response.status_code == 201
#     assert response.data['problem'] == 'Test problem'
#     assert response.data['doctor'] == doctor_profile.id
#     assert response.data['patient'] == patient_profile.id


# @pytest.mark.django_db
# def test_appointment_creation_invalid_doctor():
#     patient_user = User.objects.create_user(
#         username='arbaz_2', email='arbaz_2@example.com', password='Khan@1028', role='PATIENT'
#     )

#     client = APIClient()
#     client.force_authenticate(user=patient_user)

#     future_date = (timezone.now() + timedelta(days=5)).isoformat()

#     response = client.post(
#         '/api/appointments/',
#         {
#             'doctor': 9999,
#             'date': future_date,
#             'problem': 'Test problem',
#         },
#     )

#     assert response.status_code == 400
#     assert 'doctor' in response.data


# @pytest.mark.django_db
# def test_appointment_creation_past_date():
#     doctor_user = User.objects.create_user(
#         username='dr_smith_3', email='dr_smith_3@example.com', password='Password@123', role='DOCTOR'
#     )
#     patient_user = User.objects.create_user(
#         username='arbaz_3', email='arbaz_3@example.com', password='Khan@1028', role='PATIENT'
#     )
#     doctor_profile = Doctor.objects.get(user=doctor_user)

#     client = APIClient()
#     client.force_authenticate(user=patient_user)

#     past_date = (timezone.now() - timedelta(days=2)).isoformat()

#     response = client.post(
#         '/api/appointments/',
#         {
#             'doctor': doctor_profile.id,
#             'date': past_date,
#             'problem': 'Test problem',
#         },
#     )

#     assert response.status_code == 400
#     assert 'date' in response.data





# @pytest.mark.django_db
# def test_appointment_detail_and_update():
#     doctor_user = User.objects.create_user(
#         username='dr_smith_5', email='dr_smith_5@example.com', password='Password@123', role='DOCTOR'
#     )
#     patient_user = User.objects.create_user(
#         username='arbaz_5', email='arbaz_5@example.com', password='Khan@1028', role='PATIENT'
#     )
#     doctor_profile = Doctor.objects.get(user=doctor_user)
#     patient_profile = Patient.objects.get(user=patient_user)

#     future_date = timezone.now() + timedelta(days=2)
#     appointment = Appointment.objects.create(
#         patient=patient_profile,
#         doctor=doctor_profile,
#         date=future_date,
#         problem='Fever',
#         status='PENDING',
#     )

#     client = APIClient()
#     client.force_authenticate(user=doctor_user)

#     response = client.get(f'/api/appointments/{appointment.id}/')
#     assert response.status_code == 200
#     assert response.data['problem'] == 'Fever'

#     update_response = client.patch(
#         f'/api/appointments/{appointment.id}/', {'status': 'APPROVED'}
#     )
#     assert update_response.status_code == 200
#     assert update_response.data['status'] == 'APPROVED'


# @pytest.mark.django_db
# def test_appointment_deletion():
#     doctor_user = User.objects.create_user(
#         username='dr_smith_6', email='dr_smith_6@example.com', password='Password@123', role='DOCTOR'
#     )
#     patient_user = User.objects.create_user(
#         username='arbaz_6', email='arbaz_6@example.com', password='Khan@1028', role='PATIENT'
#     )
#     doctor_profile = Doctor.objects.get(user=doctor_user)
#     patient_profile = Patient.objects.get(user=patient_user)

#     future_date = timezone.now() + timedelta(days=2)
#     appointment = Appointment.objects.create(
#         patient=patient_profile,
#         doctor=doctor_profile,
#         date=future_date,
#         problem='Fever',
#         status='PENDING',
#     )

#     client = APIClient()
#     client.force_authenticate(user=patient_user)

#     delete_response = client.delete(f'/api/appointments/{appointment.id}/')
#     assert delete_response.status_code == 204
#     assert not Appointment.objects.filter(id=appointment.id).exists()

