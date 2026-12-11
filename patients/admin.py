from django.contrib import admin
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'gender', 'contact')
    list_filter = ('gender',)
    search_fields = ('user__username', 'user__email', 'contact')
    ordering = ('user__username',)
