from django.contrib import admin
from .models import Carrito, ItemCarrito

class ItemCarritoInline(admin.TabularInline):
    model = ItemCarrito
    extra = 0
    readonly_fields = ['fecha_agregado']

@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'usuario', 'session_key', 'get_total_items', 
        'get_total_precio', 'fecha_creacion'
    ]
    list_filter = ['fecha_creacion', 'fecha_actualizacion']
    search_fields = ['usuario__username', 'session_key']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    inlines = [ItemCarritoInline]
    ordering = ['-fecha_creacion']
    
    def get_total_items_display(self, obj):
        return obj.get_total_items()
    get_total_items_display.short_description = 'Items Totales'
    
    def get_total_precio_display(self, obj):
        return f"${obj.get_total_precio()}"
    get_total_precio_display.short_description = 'Precio Total'

@admin.register(ItemCarrito)
class ItemCarritoAdmin(admin.ModelAdmin):
    list_display = ['carrito', 'producto', 'cantidad', 'get_precio_total', 'fecha_agregado']
    list_filter = ['fecha_agregado']
    search_fields = ['producto__nombre', 'carrito__usuario__username']
    readonly_fields = ['fecha_agregado']
    ordering = ['-fecha_agregado']
    
    def get_precio_total_display(self, obj):
        return f"${obj.get_precio_total()}"
    get_precio_total_display.short_description = 'Precio Total'