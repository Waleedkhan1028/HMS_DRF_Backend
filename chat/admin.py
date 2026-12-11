from django.contrib import admin
from .models import ChatRoom, Message


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'doctor', 'patient', 'created_at')
    list_filter = ('doctor', 'patient')
    search_fields = ('doctor__username', 'patient__username')
    readonly_fields = ('created_at',)



   



# admin.site.register(ChatRoom)
admin.site.register(Message)