from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'doctor', 'date', 'status')
    list_filter = ('status',)
    search_fields = ('patient__user__username','doctor__user__username','problem',)
    ordering = ('-date',)
    
