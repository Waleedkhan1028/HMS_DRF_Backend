from django.contrib import admin
from .models import DoctorNote, Prescription


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display  = ('appointment', 'created_at')
    search_fields = ('appointment__patient__user__username',)
    readonly_fields = ('created_at',)


@admin.register(DoctorNote)
class DoctorNoteAdmin(admin.ModelAdmin):
    list_display  = ('appointment', 'diagnosis', 'created_at')
    search_fields = ('appointment__patient__user__username', 'diagnosis')
    readonly_fields = ('created_at',)
