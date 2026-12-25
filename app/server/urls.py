from django.urls import path
from django.contrib import admin
from rest_framework_simplejwt.views import TokenObtainPairView
from core.views import register, workspace

from django.http import JsonResponse
from django.db import connection


def health(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("healthz", health),
    path("admin/", admin.site.urls),
    path("api/login", TokenObtainPairView.as_view()),
    path("api/register", register),
    path("api/work", workspace),
]
