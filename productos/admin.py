from django.contrib import admin
from .models import Categoria, Producto

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activa', 'fecha_creacion']
    list_filter = ['activa', 'fecha_creacion']
    search_fields = ['nombre', 'descripcion']
    prepopulated_fields = {'slug': ('nombre',)}
    list_editable = ['activa']
    ordering = ['nombre']

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = [
        'nombre', 'categoria', 'precio', 'precio_oferta', 
        'marca', 'talla', 'disponible', 'destacado', 'fecha_creacion'
    ]
    list_filter = [
        'categoria', 'marca', 'talla', 'disponible', 
        'destacado', 'fecha_creacion'
    ]
    search_fields = ['nombre', 'descripcion', 'marca', 'modelo']
    prepopulated_fields = {'slug': ('nombre',)}
    list_editable = ['precio', 'precio_oferta', 'disponible', 'destacado']
    ordering = ['-fecha_creacion']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'categoria', 'descripcion')
        }),
        ('Detalles del Producto', {
            'fields': ('marca', 'modelo', 'talla', 'color')
        }),
        ('Precios', {
            'fields': ('precio', 'precio_oferta')
        }),
        ('Estado', {
            'fields': ('disponible', 'destacado')
        }),
        ('Imagen', {
            'fields': ('imagen',)
        }),
        ('Fechas', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        })
    )
    
    def get_precio_final_display(self, obj):
        return f"${obj.get_precio_final()}"
    get_precio_final_display.short_description = 'Precio Final'