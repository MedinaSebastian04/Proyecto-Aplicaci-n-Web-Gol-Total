from django.db import models
from django.conf import settings
from productos.models import Producto

class Carrito(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=40, null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Carrito'
        verbose_name_plural = 'Carritos'
    
    def __str__(self):
        if self.usuario:
            return f'Carrito de {self.usuario.username}'
        return f'Carrito {self.id}'
    
    def get_total_items(self):
        return sum(item.cantidad for item in self.items.all())
    
    def get_total_precio(self):
        return sum(item.get_precio_total() for item in self.items.all())
    
    def limpiar(self):
        self.items.all().delete()

class ItemCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Item del Carrito'
        verbose_name_plural = 'Items del Carrito'
        unique_together = [['carrito', 'producto']]
    
    def __str__(self):
        return f'{self.cantidad} x {self.producto.nombre}'
    
    def get_precio_total(self):
        return self.cantidad * self.producto.get_precio_final()
    
    def get_precio_unitario(self):
        return self.producto.get_precio_final()