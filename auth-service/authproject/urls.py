from django.urls import path
from django_prometheus import exports
from api.views import login, health, live, internal_me

urlpatterns = [
    path("api/auth/login/", login),
    path("api/auth/me/", internal_me),
    path("health/", health),
    path("live/", live),
    path("metrics", exports.ExportToDjangoView),
]
