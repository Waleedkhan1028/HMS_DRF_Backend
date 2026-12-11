from django.contrib import admin
from .models import Medicine, PharmacySale


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display  = ('name', 'manufacturer', 'price', 'stock', 'expiry_date', 'created_at')
    search_fields = ('name', 'manufacturer')
    list_filter = ('manufacturer',)
    ordering  = ('name',)
    readonly_fields = ('created_at',)


@admin.register(PharmacySale)
class PharmacySaleAdmin(admin.ModelAdmin):
    list_display  = ('medicine', 'quantity', 'total_price', 'prescription', 'sold_at')
    search_fields = ('medicine__name',)
    list_filter = ('sold_at',)
    ordering  = ('-sold_at',)
    readonly_fields = ('total_price', 'sold_at')
