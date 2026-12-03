import os
import uuid

import jwt
from django.http import JsonResponse

class JWTAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        if request.path.startswith("/api/catalog/"):
            authorization = request.headers.get("Authorization", "")
            if not authorization.startswith("Bearer "):
                return JsonResponse({"error": "Token requerido", "request_id": request.request_id}, status=401)
            try:
                jwt.decode(
                    authorization.split(" ", 1)[1],
                    os.getenv("JWT_SECRET", "shared-dev-jwt-secret"),
                    algorithms=["HS256"],
                    issuer="auth-service",
                )
            except jwt.ExpiredSignatureError:
                return JsonResponse({"error": "Token expirado", "request_id": request.request_id}, status=401)
            except jwt.InvalidTokenError:
                return JsonResponse({"error": "Token inválido", "request_id": request.request_id}, status=401)

        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id
        return response
