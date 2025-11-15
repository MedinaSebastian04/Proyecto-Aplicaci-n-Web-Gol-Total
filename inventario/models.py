from django.db import models
from productos.models import Producto

class Stock(models.Model):
    producto = models.OneToOneField(Producto, on_delete=models.CASCADE, related_name='stock')
    cantidad = models.PositiveIntegerField(default=0)
    cantidad_minima = models.PositiveIntegerField(default=5)
    cantidad_maxima = models.PositiveIntegerField(default=100)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    ubicacion = models.CharField(max_length=100, blank=True, help_text="Ubicación en almacén")
    
    class Meta:
        verbose_name = 'Stock'
        verbose_name_plural = 'Stocks'
    
    def __str__(self):
        return f'Stock de {self.producto.nombre}: {self.cantidad} unidades'
    
    def esta_disponible(self):
        return self.cantidad > 0
    
    def necesita_restock(self):
        return self.cantidad <= self.cantidad_minima
    
    def puede_vender(self, cantidad_solicitada):
        return self.cantidad >= cantidad_solicitada
    
    def reducir_stock(self, cantidad):
        if self.puede_vender(cantidad):
            self.cantidad -= cantidad
            self.save()
            return True
        return False
    
    def aumentar_stock(self, cantidad):
        self.cantidad += cantidad
        self.save()

class MovimientoStock(models.Model):
    TIPO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('AJUSTE', 'Ajuste'),
        ('DEVOLUCION', 'Devolución'),
    ]
    
    stock = models.ForeignKey(Stock, related_name='movimientos', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    cantidad = models.IntegerField()
    motivo = models.CharField(max_length=200)
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.CharField(max_length=100, blank=True)
    
    class Meta:
        verbose_name = 'Movimiento de Stock'
        verbose_name_plural = 'Movimientos de Stock'
        ordering = ['-fecha']
    
    def __str__(self):
        return f'{self.tipo}: {self.cantidad} - {self.stock.producto.nombre}'