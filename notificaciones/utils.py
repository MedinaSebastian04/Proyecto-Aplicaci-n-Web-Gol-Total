from django.core.mail import send_mail
from django.conf import settings
from .models import Notificacion

def enviar_notificacion(email, asunto, mensaje, guardar=True):
    """Envía un correo y opcionalmente guarda el registro en DB."""
    if not email:
        return False
    try:
        send_mail(
            subject=asunto,
            message=mensaje,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@tiendafutbol.com'),
            recipient_list=[email],
            fail_silently=False,
        )
        if guardar:
            Notificacion.objects.create(destinatario=email, asunto=asunto, mensaje=mensaje, enviado=True)
        return True
    except Exception as e:
        # Guardar como no enviado si hay error
        if guardar:
            Notificacion.objects.create(destinatario=email, asunto=asunto, mensaje=str(e), enviado=False)
        return False
