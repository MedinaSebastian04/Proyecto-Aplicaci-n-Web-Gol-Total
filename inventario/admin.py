from django.contrib import admin
from .models import Stock, MovimientoStock

class MovimientoStockInline(admin.TabularInline):
    model = MovimientoStock
    extra = 0
    readonly_fields = ['fecha']

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = [
        'producto', 'cantidad', 'cantidad_minima', 'cantidad_maxima',
        'esta_disponible', 'necesita_restock', 'ubicacion', 'fecha_actualizacion'
    ]
    list_filter = ['fecha_actualizacion']
    search_fields = ['producto__nombre', 'ubicacion']
    list_editable = ['cantidad', 'cantidad_minima', 'cantidad_maxima', 'ubicacion']
    readonly_fields = ['fecha_actualizacion']
    inlines = [MovimientoStockInline]
    ordering = ['producto__nombre']
    
    def esta_disponible_display(self, obj):
        return "✅" if obj.esta_disponible() else "❌"
    esta_disponible_display.short_description = 'Disponible'
    esta_disponible_display.boolean = True
    
    def necesita_restock_display(self, obj):
        return "⚠️" if obj.necesita_restock() else "✅"
    necesita_restock_display.short_description = 'Necesita Restock'
    necesita_restock_display.boolean = True
    
    # Colorear filas según el stock
    def get_list_display(self, request):
        return super().get_list_display(request)
    
    class Media:
        css = {
            'all': ('admin/css/stock_admin.css',)
        }

@admin.register(MovimientoStock)
class MovimientoStockAdmin(admin.ModelAdmin):
    list_display = [
        'stock', 'tipo', 'cantidad', 'motivo', 'usuario', 'fecha'
    ]
    list_filter = ['tipo', 'fecha']
    search_fields = ['stock__producto__nombre', 'motivo', 'usuario']
    readonly_fields = ['fecha']
    ordering = ['-fecha']
    
    fieldsets = (
        ('Información del Movimiento', {
            'fields': ('stock', 'tipo', 'cantidad')
        }),
        ('Detalles', {
            'fields': ('motivo', 'usuario')
        }),
        ('Fecha', {
            'fields': ('fecha',),
            'classes': ('collapse',)
        })
    )
    
    def save_model(self, request, obj, form, change):
        if not obj.usuario:
            obj.usuario = request.user.username
        super().save_model(request, obj, form, change)