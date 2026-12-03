import os
import sys
import uuid

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

AUTH_URL = os.getenv("AUTH_URL", "http://localhost:8000")
CATALOG_URL = os.getenv("CATALOG_URL", "http://localhost:8001")

session = requests.Session()
session.mount("http://", HTTPAdapter(max_retries=Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
)))

request_id = str(uuid.uuid4())
headers = {"X-Request-ID": request_id, "Content-Type": "application/json"}

try:
    login = session.post(
        AUTH_URL + "/api/auth/login/",
        json={"username": "demo", "password": "demo123"},
        headers=headers,
        timeout=5,
    )
    print("LOGIN", login.status_code, login.json())
except requests.RequestException as exc:
    print("LOGIN", 503, {"error": str(exc)})
    sys.exit(3)

if login.status_code != 200:
    sys.exit(1)

token = login.json()["access_token"]
catalog_headers = {**headers, "Authorization": "Bearer " + token}
try:
    catalog = session.get(
        CATALOG_URL + "/api/catalog/products/",
        headers=catalog_headers,
        timeout=5,
    )
    print("CATALOG", catalog.status_code, catalog.json())
except requests.RequestException as exc:
    print("CATALOG", 503, {"error": str(exc)})
    sys.exit(3)

if catalog.status_code == 401:
    sys.exit(2)
if catalog.status_code != 200:
    sys.exit(4)
