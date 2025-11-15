from django.contrib import admin
from .models import Usuario

@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'nombre_completo', 'apellido', 'telefono', 'is_active')
    search_fields = ('username', 'email', 'nombre_completo')

