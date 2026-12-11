from django.contrib import admin
from .models import LabTest, LabReport


@admin.register(LabTest)
class LabTestAdmin(admin.ModelAdmin):
    list_display  = ('name', 'price')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(LabReport)
class LabReportAdmin(admin.ModelAdmin):
    list_display = ('test', 'appointment', 'status', 'report_date')
    search_fields = ('test__name', 'appointment__patient__user__username')
    list_filter = ('status', 'report_date')
    ordering = ('-report_date',)
    readonly_fields = ('report_date',)
