import datetime
import json
import os
import uuid

import jwt
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET

JWT_SECRET = os.getenv("JWT_SECRET", "shared-dev-jwt-secret")
JWT_TTL_MINUTES = int(os.getenv("JWT_TTL_MINUTES", "30"))

def request_id(request):
    return request.headers.get("X-Request-ID", str(uuid.uuid4()))

@csrf_exempt
@require_POST
def login(request):
    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON inválido"}, status=400)

    username = body.get("username")
    password = body.get("password")
    expected_user = os.getenv("AUTH_DEMO_USER", "demo")
    expected_password = os.getenv("AUTH_DEMO_PASSWORD", "demo123")
    if username != expected_user or password != expected_password:
        return JsonResponse({"error": "Credenciales inválidas"}, status=401)

    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "sub": username,
        "user_id": 1,
        "iat": now,
        "exp": now + datetime.timedelta(minutes=JWT_TTL_MINUTES),
        "iss": "auth-service",
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return JsonResponse({"access_token": token, "token_type": "Bearer", "expires_in": JWT_TTL_MINUTES * 60})

@require_GET
def internal_me(request):
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return JsonResponse({"error": "Token requerido"}, status=401)
    try:
        payload = jwt.decode(
            auth.split(" ", 1)[1],
            JWT_SECRET,
            algorithms=["HS256"],
            issuer="auth-service",
        )
    except jwt.ExpiredSignatureError:
        return JsonResponse({"error": "Token expirado"}, status=401)
    except jwt.InvalidTokenError:
        return JsonResponse({"error": "Token inválido"}, status=401)
    return JsonResponse({"user": payload["sub"], "user_id": payload["user_id"]})

@require_GET
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse({
            "status": "healthy",
            "database": "connected",
            "request_id": request_id(request),
        })
    except Exception as exc:
        return JsonResponse({
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(exc),
            "request_id": request_id(request),
        }, status=503)

@require_GET
def live(request):
    return JsonResponse({"status": "alive"})
