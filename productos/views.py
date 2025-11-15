from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q, Min, Max
from django.http import JsonResponse
from .models import Categoria, Producto

def lista_productos(request):
    """Vista principal del catálogo de productos con filtros avanzados"""
    productos = Producto.objects.filter(disponible=True)
    categorias = Categoria.objects.filter(activa=True)
    
    # Obtener parámetros de filtros
    categoria_slug = request.GET.get('categoria')
    query = request.GET.get('q')
    precio_min = request.GET.get('precio_min')
    precio_max = request.GET.get('precio_max')
    marca = request.GET.get('marca')
    talla = request.GET.get('talla')
    color = request.GET.get('color')
    destacados = request.GET.get('destacados')
    en_oferta = request.GET.get('en_oferta')
    
    # Filtrar por categoría si se especifica
    if categoria_slug:
        categoria = get_object_or_404(Categoria, slug=categoria_slug, activa=True)
        productos = productos.filter(categoria=categoria)
    else:
        categoria = None
    
    # Filtrar por búsqueda
    if query:
        productos = productos.filter(
            Q(nombre__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(marca__icontains=query) |
            Q(color__icontains=query) |
            Q(modelo__icontains=query)
        )
    
    # Filtros adicionales
    if precio_min:
        try:
            productos = productos.filter(precio__gte=float(precio_min))
        except ValueError:
            pass
    
    if precio_max:
        try:
            productos = productos.filter(precio__lte=float(precio_max))
        except ValueError:
            pass
    
    if marca:
        productos = productos.filter(marca__icontains=marca)
    
    if talla and talla != 'todas':
        productos = productos.filter(talla=talla)
    
    if color:
        productos = productos.filter(color__icontains=color)
    
    if destacados == 'true':
        productos = productos.filter(destacado=True)
    
    if en_oferta == 'true':
        productos = productos.filter(precio_oferta__isnull=False)
    
    # Ordenamiento
    orden = request.GET.get('orden', 'nuevo')
    if orden == 'precio_asc':
        productos = productos.order_by('precio')
    elif orden == 'precio_desc':
        productos = productos.order_by('-precio')
    elif orden == 'nombre':
        productos = productos.order_by('nombre')
    elif orden == 'popularidad':
        productos = productos.order_by('-destacado', '-fecha_creacion')
    else:  # nuevo (por defecto)
        productos = productos.order_by('-fecha_creacion')
    
    # Obtener datos para los filtros
    marcas_disponibles = Producto.objects.filter(disponible=True).exclude(marca='').values_list('marca', flat=True).distinct()
    tallas_disponibles = Producto.objects.filter(disponible=True).exclude(talla='UNICO').values_list('talla', flat=True).distinct()
    colores_disponibles = Producto.objects.filter(disponible=True).exclude(color='').values_list('color', flat=True).distinct()
    
    # Obtener rango de precios
    productos_precio = Producto.objects.filter(disponible=True).aggregate(
        precio_minimo=Min('precio'),
        precio_maximo=Max('precio')
    )
    
    # Paginación
    paginator = Paginator(productos, 12)  # 12 productos por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'productos': page_obj,
        'categorias': categorias,
        'categoria_actual': categoria,
        'query': query or '',
        'orden_actual': orden,
        
        # Filtros aplicados
        'precio_min': precio_min or '',
        'precio_max': precio_max or '',
        'marca_actual': marca or '',
        'talla_actual': talla or '',
        'color_actual': color or '',
        'destacados_actual': destacados == 'true',
        'en_oferta_actual': en_oferta == 'true',
        
        # Opciones para filtros
        'marcas_disponibles': sorted(marcas_disponibles),
        'tallas_disponibles': tallas_disponibles,
        'colores_disponibles': sorted(colores_disponibles),
        'precio_minimo': productos_precio['precio_minimo'] or 0,
        'precio_maximo': productos_precio['precio_maximo'] or 1000,
        
        # Total de resultados
        'total_productos': productos.count() if hasattr(productos, 'count') else len(productos),
    }
    
    return render(request, 'productos/lista_avanzada.html', context)

def detalle_producto(request, id, slug):
    """Vista de detalle de un producto específico"""
    producto = get_object_or_404(Producto, id=id, slug=slug, disponible=True)
    
    # Productos relacionados de la misma categoría
    productos_relacionados = Producto.objects.filter(
        categoria=producto.categoria,
        disponible=True
    ).exclude(id=producto.id)[:4]
    
    context = {
        'producto': producto,
        'productos_relacionados': productos_relacionados,
    }
    
    return render(request, 'productos/detalle.html', context)

def productos_por_categoria(request, slug):
    """Vista de productos por categoría específica"""
    categoria = get_object_or_404(Categoria, slug=slug, activa=True)
    productos = Producto.objects.filter(
        categoria=categoria, 
        disponible=True
    ).order_by('-fecha_creacion')
    
    # Paginación
    paginator = Paginator(productos, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'categoria': categoria,
        'productos': page_obj,
    }
    
    return render(request, 'productos/categoria.html', context)

def productos_destacados(request):
    """Vista de productos destacados"""
    productos = Producto.objects.filter(
        destacado=True, 
        disponible=True
    ).order_by('-fecha_creacion')
    
    paginator = Paginator(productos, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'productos': page_obj,
        'titulo': 'Productos Destacados',
    }
    
    return render(request, 'productos/destacados.html', context)

def inicio(request):
    """Vista de página de inicio"""
    productos_destacados = Producto.objects.filter(
        destacado=True, 
        disponible=True
    )[:8]
    
    productos_nuevos = Producto.objects.filter(
        disponible=True
    ).order_by('-fecha_creacion')[:8]
    
    categorias = Categoria.objects.filter(activa=True)[:6]
    
    context = {
        'productos_destacados': productos_destacados,
        'productos_nuevos': productos_nuevos,
        'categorias': categorias,
    }
    
    return render(request, 'productos/inicio.html', context)

def busqueda_api(request):
    """API para búsqueda de productos con autocompletado"""
    query = request.GET.get('q', '')
    
    if len(query) < 2:
        return JsonResponse({'productos': [], 'sugerencias': []})
    
    # Buscar productos
    productos = Producto.objects.filter(
        Q(nombre__icontains=query) |
        Q(descripcion__icontains=query) |
        Q(marca__icontains=query) |
        Q(color__icontains=query),
        disponible=True
    )[:8]  # Limitar a 8 resultados
    
    # Crear lista de productos para JSON
    productos_data = []
    for producto in productos:
        productos_data.append({
            'id': producto.id,
            'nombre': producto.nombre,
            'precio': str(producto.get_precio_final()),
            'imagen': producto.imagen.url if producto.imagen else '',
            'categoria': producto.categoria.nombre,
            'url': producto.get_absolute_url(),
            'destacado': producto.destacado,
        })
    
    # Generar sugerencias de búsqueda
    sugerencias = []
    marcas = Producto.objects.filter(
        marca__icontains=query, 
        disponible=True
    ).exclude(marca='').values_list('marca', flat=True).distinct()[:3]
    
    categorias = Categoria.objects.filter(
        nombre__icontains=query, 
        activa=True
    ).values_list('nombre', flat=True)[:3]
    
    for marca in marcas:
        sugerencias.append({'tipo': 'marca', 'texto': marca})
    
    for categoria in categorias:
        sugerencias.append({'tipo': 'categoria', 'texto': categoria})
    
    return JsonResponse({
        'productos': productos_data,
        'sugerencias': sugerencias,
        'total': productos.count()
    })

def filtros_api(request):
    """API para obtener opciones de filtros dinámicamente"""
    categoria_slug = request.GET.get('categoria')
    
    productos_base = Producto.objects.filter(disponible=True)
    if categoria_slug:
        categoria = get_object_or_404(Categoria, slug=categoria_slug, activa=True)
        productos_base = productos_base.filter(categoria=categoria)
    
    # Obtener opciones disponibles
    marcas = productos_base.exclude(marca='').values_list('marca', flat=True).distinct()
    tallas = productos_base.exclude(talla='UNICO').values_list('talla', flat=True).distinct()
    colores = productos_base.exclude(color='').values_list('color', flat=True).distinct()
    
    # Rangos de precio
    precio_range = productos_base.aggregate(
        min_precio=Min('precio'),
        max_precio=Max('precio')
    )
    
    return JsonResponse({
        'marcas': sorted(list(marcas)),
        'tallas': list(tallas),
        'colores': sorted(list(colores)),
        'precio_min': precio_range['min_precio'] or 0,
        'precio_max': precio_range['max_precio'] or 1000,
    })