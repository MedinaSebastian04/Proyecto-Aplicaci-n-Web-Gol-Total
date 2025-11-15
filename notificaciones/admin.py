from django.contrib import admin
from .models import Notificacion

@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'titulo', 'leido', 'fecha_creacion')
    list_filter = ('leido',)
    search_fields = ('titulo', 'mensaje', 'usuario__username')
    ordering = ('-fecha_creacion',)

