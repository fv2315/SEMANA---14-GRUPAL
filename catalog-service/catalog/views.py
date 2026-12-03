import os
import uuid

import requests
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Product

@require_GET
def live(request):
    return JsonResponse({"status": "alive"})

@require_GET
def products(request):
    if not Product.objects.exists():
        Product.objects.bulk_create([
            Product(name="Laptop Pro", price="3499.00", stock=8),
            Product(name="Teclado Mecánico", price="289.90", stock=25),
            Product(name="Monitor 27\"", price="899.50", stock=12),
        ])

    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    items = [item.as_dict() for item in Product.objects.all()]
    return JsonResponse({"request_id": request_id, "products": items})

@require_GET
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

        auth_url = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000")
        dependency_status = "unknown"
        try:
            response = requests.get(auth_url + "/health/", timeout=2)
            dependency_status = "healthy" if response.status_code == 200 else "unhealthy"
        except requests.RequestException:
            dependency_status = "unhealthy"

        status_code = 200 if dependency_status == "healthy" else 503
        return JsonResponse({
            "status": "healthy" if status_code == 200 else "unhealthy",
            "database": "connected",
            "auth_dependency": dependency_status,
            "request_id": request.headers.get("X-Request-ID", str(uuid.uuid4())),
        }, status=status_code)
    except Exception as exc:
        return JsonResponse({
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(exc),
        }, status=503)
