from django.urls import path
from .views import DoctorNoteDetailView, PrescriptionDetailView, PrescriptionListView

urlpatterns = [
    path('notes/<int:appointment_id>/', DoctorNoteDetailView.as_view(), name='doctor_note_detail'),
    path('prescriptions/<int:appointment_id>/', PrescriptionDetailView.as_view(), name='prescription_detail'),
    path('prescriptions/', PrescriptionListView.as_view(), name='prescription_list'),
]
