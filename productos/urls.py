from django.urls import path
from . import views

app_name = 'productos'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('productos/', views.lista_productos, name='lista'),
    path('categoria/<slug:slug>/', views.productos_por_categoria, name='categoria'),
    path('destacados/', views.productos_destacados, name='destacados'),
    path('producto/<int:id>/<slug:slug>/', views.detalle_producto, name='detalle'),
    # APIs para búsqueda avanzada
    path('api/busqueda/', views.busqueda_api, name='busqueda_api'),
    path('api/filtros/', views.filtros_api, name='filtros_api'),
]