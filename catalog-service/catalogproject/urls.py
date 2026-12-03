from django.urls import path
from django_prometheus import exports
from catalog.views import products, health, live

urlpatterns = [
    path("api/catalog/products/", products),
    path("health/", health),
    path("live/", live),
    path("metrics", exports.ExportToDjangoView),
]
