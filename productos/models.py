from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    slug = models.SlugField(max_length=100, unique=True)
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
    
    def get_absolute_url(self):
        return reverse('productos:categoria', args=[self.slug])

class Producto(models.Model):
    TALLAS_CHOICES = [
        ('XS', 'Extra Small'),
        ('S', 'Small'),
        ('M', 'Medium'),
        ('L', 'Large'),
        ('XL', 'Extra Large'),
        ('XXL', 'Double Extra Large'),
        ('UNICO', 'Talla Única'),
    ]
    
    nombre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    categoria = models.ForeignKey(Categoria, related_name='productos', on_delete=models.CASCADE)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    precio_oferta = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    marca = models.CharField(max_length=100, blank=True)
    modelo = models.CharField(max_length=100, blank=True)
    talla = models.CharField(max_length=10, choices=TALLAS_CHOICES, default='UNICO')
    color = models.CharField(max_length=50, blank=True)
    imagen = models.ImageField(upload_to='productos/%Y/%m/%d/', blank=True)
    disponible = models.BooleanField(default=True)
    destacado = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['id', 'slug']),
            models.Index(fields=['nombre']),
            models.Index(fields=['categoria']),
            models.Index(fields=['precio']),
            models.Index(fields=['-fecha_creacion']),
        ]
    
    def __str__(self):
        return self.nombre
    
    def get_absolute_url(self):
        return reverse('productos:detalle', args=[self.id, self.slug])
    
    def get_precio_final(self):
        if self.precio_oferta:
            return self.precio_oferta
        return self.precio
    
    def tiene_descuento(self):
        return self.precio_oferta is not None and self.precio_oferta < self.precio
    
    def porcentaje_descuento(self):
        if self.tiene_descuento():
            return round(((self.precio - self.precio_oferta) / self.precio) * 100)
        return 0