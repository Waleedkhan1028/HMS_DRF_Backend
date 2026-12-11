from django.urls import path
from .views import AppointmentListCreateView, AppointmentDetailView, AppointmentReminderCheckView

urlpatterns = [
    path('', AppointmentListCreateView.as_view(), name='appointment_list_create'),
    path('<int:pk>/', AppointmentDetailView.as_view(), name='appointment_detail'),
    path('trigger-reminders/', AppointmentReminderCheckView.as_view(), name='appointment_trigger_reminders'),
]

