from django.contrib import admin
from .models import Pedido, ItemPedido

class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ['precio']

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = [
        'numero_pedido', 'nombre', 'apellido', 'email', 'estado', 
        'metodo_pago', 'total', 'pagado', 'fecha_creacion'
    ]
    list_filter = [
        'estado', 'metodo_pago', 'pagado', 'fecha_creacion'
    ]
    search_fields = [
        'numero_pedido', 'nombre', 'apellido', 'email', 'telefono'
    ]
    list_editable = ['estado', 'pagado']
    readonly_fields = ['numero_pedido', 'fecha_creacion', 'fecha_actualizacion']
    inlines = [ItemPedidoInline]
    ordering = ['-fecha_creacion']
    
    fieldsets = (
        ('Información del Pedido', {
            'fields': ('numero_pedido', 'usuario', 'estado', 'metodo_pago', 'pagado')
        }),
        ('Datos del Cliente', {
            'fields': ('nombre', 'apellido', 'email', 'telefono')
        }),
        ('Dirección de Envío', {
            'fields': ('direccion', 'ciudad', 'codigo_postal')
        }),
        ('Detalles Financieros', {
            'fields': ('total',)
        }),
        ('Notas', {
            'fields': ('notas',)
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        })
    )
    
    def save_model(self, request, obj, form, change):
        if not obj.numero_pedido:
            # Generar número de pedido único
            import uuid
            obj.numero_pedido = f"PED-{uuid.uuid4().hex[:8].upper()}"
        super().save_model(request, obj, form, change)

@admin.register(ItemPedido)
class ItemPedidoAdmin(admin.ModelAdmin):
    list_display = ['pedido', 'producto', 'precio', 'cantidad', 'get_precio_total']
    list_filter = ['pedido__fecha_creacion']
    search_fields = ['producto__nombre', 'pedido__numero_pedido']
    ordering = ['-pedido__fecha_creacion']
    
    def get_precio_total_display(self, obj):
        return f"${obj.get_precio_total()}"
    get_precio_total_display.short_description = 'Precio Total'