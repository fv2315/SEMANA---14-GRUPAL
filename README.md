# Ecosistema Auth + Catalogo

Practica de microservicios con dos servicios Django independientes, PostgreSQL por servicio, Docker Compose y Kubernetes.

## Arquitectura

```mermaid
flowchart LR
    C[Cliente / Postman] -->|HTTP + JWT| I[Ingress NGINX]
    I -->|/api/auth| A[auth-service x2]
    I -->|/api/catalog| CA[catalog-service x2]
    A --> AD[(auth PostgreSQL)]
    CA --> CD[(catalog PostgreSQL)]
    CA -->|requests + retry + timeout| A
```

Los datos no se unen entre bases: el login y el JWT pertenecen al dominio Auth; el catalogo pertenece al dominio Catalogo. El middleware valida la firma, emisor y expiracion sin consultar la base.

## Ejecucion local

```powershell
Copy-Item .env.example .env
docker compose up --build
python -m pip install -r requirements-client.txt
python scripts/client.py
```

Credenciales demo: `demo / demo123`.

## Endpoints

| Metodo | Servicio | Endpoint | Headers | Timeout | Respuestas |
|---|---|---|---|---|---|
| POST | Auth | `/api/auth/login/` | `Content-Type`, `X-Request-ID` | 5 s | 200, 400, 401 |
| GET | Auth | `/api/auth/me/` | `Authorization: Bearer <jwt>` | 5 s | 200, 401 |
| GET | Catalogo | `/api/catalog/products/` | `Authorization`, `X-Request-ID` | 5 s | 200, 401 |
| GET | Ambos | `/health/` | `X-Request-ID` | 5 s | 200, 503 |

El cliente HTTP usa 3 reintentos para 429/500/502/503/504 y backoff exponencial `0.5 * 2^n`. Cada llamada propaga `X-Request-ID`.

## Docker

Las imagenes usan build multi-stage y ejecutan como usuario `app` sin privilegios. Cada servicio tiene variables separadas y una base PostgreSQL independiente.

```powershell
docker compose ps
docker compose logs auth-service
docker compose logs catalog-service
```

## Kubernetes

```powershell
minikube start
docker compose build
minikube image load auth-service:latest
minikube image load catalog-service:latest
kubectl apply -f k8s/
kubectl get pods,svc,ingress
kubectl scale deployment/catalog-deploy --replicas=3
kubectl rollout status deployment/catalog-deploy
kubectl get pods -w
```

Los Deployments usan `/health/` (base de datos y dependencia) para readiness y `/live/` (proceso) para liveness, evitando reinicios en cascada si una dependencia falla. Incluyen rolling update con `maxSurge=1` y `maxUnavailable=0`, ConfigMap, Secret y NetworkPolicies que restringen el trafico entrante. El cluster debe tener un CNI que aplique NetworkPolicy e Ingress NGINX instalado (`minikube addons enable ingress`).

## Escalado y pruebas

```powershell
kubectl scale deployment/auth-deploy --replicas=3
kubectl scale deployment/catalog-deploy --replicas=3
kubectl get deployment
```

Prueba corta de carga con PowerShell:

```powershell
1..100 | ForEach-Object { Invoke-WebRequest -Uri http://localhost:8001/health/ -UseBasicParsing | Out-Null }
```

## Reflexion tecnica

- **Monolito vs microservicios:** el monolito justifica simplicidad, consistencia fuerte y baja complejidad operativa para equipos pequenos o dominios todavia indefinidos. Los microservicios justifican despliegues independientes, escalado granular y equipos separados cuando existen bounded contexts claros y se puede asumir la complejidad distribuida.
- **Sin readinessProbe:** Kubernetes no diferencia “pod iniciado” de “listo para trafico”. Puede enviar peticiones mientras Django/migraciones o PostgreSQL aun no estan disponibles, aumentando 502/503 y fallos durante rollout.
- **Escala sin downtime:** los nuevas replicas pasan readiness antes de recibir trafico; el rolling update crea pods nuevos y solo elimina pod antiguos al terminar. Service balancea las replicas y `maxUnavailable: 0` evita vaciar la capacidad.

## Capturas para la entrega

Guardar en `screenshots/` capturas reales de `kubectl get pods,svc,ingress`, logs, `kubectl scale`, JWT devuelto por login, pruebas 401 y `health`, junto con el resultado de carga. Estas evidencias dependen de ejecutar el despliegue en un cluster; no se deben sustituir por resultados inventados.
