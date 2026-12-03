from django.conf import settings


def barbearia_info(request):
    return {"BARBEARIA": settings.BARBEARIA_CONFIG}
