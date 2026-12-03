import os
import uuid

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def call_auth_service(endpoint: str, headers=None, timeout=3):
    base_url = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000").rstrip("/")
    session = requests.Session()
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"],
    )
    session.mount("http://", HTTPAdapter(max_retries=retry))
    session.headers.update(headers or {})
    session.headers.setdefault("X-Request-ID", str(uuid.uuid4()))
    try:
        return session.get(base_url + endpoint, timeout=timeout)
    except requests.RequestException as exc:
        return {"error": str(exc), "status": 503}
